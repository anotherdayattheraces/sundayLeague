import unreal,time,math,traceback,os
# measures passes to a moving team-mate: run in a -game session on L_FootballPitch_1?Match?Drill=Pass. Blue attacks +X.
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
W=unreal.GameplayStatics; V=unreal.Vector; P=lambda o,n:o.get_editor_property(n)
def norm(a): return (a+180)%360-180
def world():
    for o in unreal.ObjectIterator(unreal.GameModeBase):
        if o.get_class().get_name()=='BP_FootballGameMode_C' and not o.get_name().startswith('Default') and o.get_world(): return o
A=(1,0); S=1; J=0
# name, runner x, y, run direction, sprint, kick, powers ; the passer stands at (-1200,0)
R=[('ahead_wide_jog',0,700,A,J),('ahead_wide_sprint',0,-700,A,S),('ahead_jog',800,300,A,J),('ahead_far_sprint',800,-1200,A,S),('straight_sprint',1500,0,A,S),
 ('standing',1200,500,None,J),('square_sprint',-1200,1200,A,S),('square_jog',-1200,-1500,A,J),('diag_in_sprint',300,900,(.8,-.6),S),('diag_out_jog',300,500,(.8,.6),J),('sideways_jog',600,-600,(0,1),J),('coming_back_jog',1000,400,(-1,0),J),('long_sprint',1500,1500,A,S)]
C=[('ThroughBall',)+r+(p,) for r in R for p in(.2,.9)]+[('ShortPass',)+R[i]+(p,) for i in(0,1,3,5,6,8,10) for p in(.2,.9)]+[('LoftedThrough',)+R[i]+(.5,) for i in(1,4,12)]
def flow():
    t=time.time()
    while time.time()-t<100 and not(world() and P(world(),'Ball') and P(world(),'Player')): yield .2
    g=world(); yield 1.5
    ball=P(g,'Ball'); me=W.get_player_pawn(g,0); al=list(W.get_all_actors_of_class(g,me.get_class())); pc=W.get_player_controller(g,0)
    run=next(a for a in al if a!=me and a.call_method('GetTeam')==0 and not P(a,'bIsKeeper')); rest=[a for a in al if a not in(me,run)]
    for c in ('t.MaxFPS 60','r.ScreenPercentage 20'): unreal.SystemLibrary.execute_console_command(g,c)
    def stick(a,d,sprint=False):
        if not d: d=(0,0)
        x,y=d
        if a.is_player_controlled():
            c=W.get_player_camera_manager(g,0).get_camera_rotation().yaw; f=unreal.MathLibrary.get_forward_vector(unreal.Rotator(0,0,c)); r=(-f.y,f.x); x,y=(x*r[0]+y*r[1],x*f.x+y*f.y)
        else: x,y=y,x
        a.call_method('HandleMove',(unreal.Vector2D(x,y),)); a.call_method('SetSprintHeld',(bool(sprint),))
    W.set_global_time_dilation(g,2.0); res={}
    for k,(kind,n,x,y,d,sp,pw) in enumerate(C[-1:] if os.environ.get('CHOICE') else C):
        if W.get_player_pawn(g,0)!=me: pc.possess(me)
        while P(g,'bRestartPending'): yield .1
        for i,a in enumerate(al):
            P(a,'BallControl').call_method('SetPossession',(False,False)); P(a,'PlayerAI').set_component_tick_enabled(False); stick(a,None)
        for i,a in enumerate(rest): a.set_actor_location(V(-4600+150*i,3200,92),False,True)
        me.set_actor_location(V(-1200,0,92),False,True); lead=1.0; v=(P(run,'SprintSpeed') if sp else P(run,'JogSpeed')) if d else 0; dx,dy=d or(0,0)
        run.set_actor_location(V(x-dx*v*lead,y-dy*v*lead,92),False,True); aim=(x+1200,y); L=math.hypot(*aim); aim=(aim[0]/L,aim[1]/L)
        ball.call_method('ResetBall',(V(-1200+45*aim[0],45*aim[1],11.5),)); w0=W.get_time_seconds(g)
        kick=P(me,'Kicking'); kc=P(kick,'KickCount'); q=False
        while W.get_time_seconds(g)-w0<3 and P(kick,'KickCount')==kc:
            T=W.get_time_seconds(g)-w0; stick(run,d,sp)
            if not q: stick(me,aim if T>.75 else None)
            if T>.9 and not q: kick.call_method('QueueKick',(kind,pw)); q=True; stick(me,None)
            yield 0
        if P(kick,'KickCount')==kc: log('CASE',kind,n,pw,'NOKICK'); continue
        tgt=P(kick,'LockTarget'); s=run.get_actor_location(); v0=run.get_velocity(); sp0=math.hypot(v0.x,v0.y); hd=math.degrees(math.atan2(v0.y,v0.x)) if sp0>100 else 0.0
        t0=W.get_time_seconds(g); got=None; lo=9e9; turn=0; near=9e9; tr=[]; bc=P(run,'BallControl'); last=t0; ang=hd; rate=0; brake=0; ps=sp0; rx=0
        while W.get_time_seconds(g)-t0<4 and not got:
            yield 0
            now=W.get_time_seconds(g); T=now-t0; dt=now-last
            if dt<=0: continue
            last=now; stick(run,d or(1,0),sp); l=run.get_actor_location(); u=run.get_velocity(); b=ball.get_actor_location(); sp1=math.hypot(u.x,u.y); near=min(near,math.hypot(b.x-l.x,b.y-l.y))
            if sp1>100: a=math.degrees(math.atan2(u.y,u.x)); turn=max(turn,abs(norm(a-hd)))
            lo=min(lo,sp1); tr.append(f'{T:.2f}:{l.x:.0f},{l.y:.0f},{sp1:.0f}|{b.x:.0f},{b.y:.0f},{ball.get_velocity().length():.0f}')
            if P(bc,'bHasBall'): got=(T,sp1,l,b)
        keep=False
        if got:
            e=W.get_time_seconds(g); lo2=9e9
            while W.get_time_seconds(g)-e<.6: stick(run,d or(1,0),sp); yield 0; u=run.get_velocity(); lo2=min(lo2,math.hypot(u.x,u.y))
            keep=bool(P(bc,'bHasBall')); T,sp1,l,b=got
            log('CASE',kind,n,pw,'GOT',f't={T:.2f} v0={sp0:.0f} low={lo:.0f} atball={sp1:.0f} after={lo2:.0f} turn={turn:.0f} runner_dx={l.x-s.x:.0f} dy={l.y-s.y:.0f} launch={P(kick,"LastKickSpeed"):.1f} err={P(kick,"LastKickError"):.1f} kept={keep} right_man={tgt==run}')
        else: log('CASE',kind,n,pw,'MISS',f'v0={sp0:.0f} low={lo:.0f} turn={turn:.0f} nearest={near:.0f} launch={P(kick,"LastKickSpeed"):.1f} err={P(kick,"LastKickError"):.1f} right_man={tgt==run}')
        log('TR',kind,n,pw,' '.join(tr[::6]))
    # who gets the pass: team-mate 1 and 2 as (distance m, degrees off the stick), power, expected
    two=[a for a in rest if a.call_method('GetTeam')==0 and not P(a,'bIsKeeper')][0]
    for i,(kind,a1,a2,pw,want) in enumerate([('ShortPass',(20,0),(12,20),.15,0),('ShortPass',(20,0),(12,20),.15,1),('ShortPass',(10,4),(25,-4),.15,1),('ShortPass',(10,4),(25,-4),1.0,2),('ShortPass',(15,3),(15,-25),.15,1),('ThroughBall',(18,2),(14,-28),.3,1)]):
        yield .3
        while P(g,'bRestartPending'): yield .1
        pc.possess(me) if W.get_player_pawn(g,0)!=me else None
        for a in al: P(a,'BallControl').call_method('SetPossession',(False,False)); P(a,'PlayerAI').set_component_tick_enabled(False); stick(a,None)
        me.set_actor_location(V(-1200,0,92),False,True)
        for i2,a in enumerate(rest): a.set_actor_location(V(-4600+150*i2,3200,92),False,True)
        for a,(m,dg) in((run,a1),(two,a2)): a.set_actor_location(V(-1200+100*m*math.cos(math.radians(dg)),100*m*math.sin(math.radians(dg)),92),False,True)
        ball.call_method('ResetBall',(V(-1155,0,11.5),)); kick=P(me,'Kicking'); kc=P(kick,'KickCount'); w0=W.get_time_seconds(g); q=False
        while W.get_time_seconds(g)-w0<3 and P(kick,'KickCount')==kc:
            T=W.get_time_seconds(g)-w0; stick(me,(1,0) if T>.7 and not q else None)
            if T>.9 and not q: kick.call_method('QueueKick',(kind,pw)); q=True
            yield 0
        tg=P(kick,'LockTarget')
        if want: log('PASS' if tg==(run,two)[want-1] else 'BAD','choice',i,kind,a1,a2,pw,'chose',1 if tg==run else 2 if tg==two else tg,f'off={P(kick,"LockBestAngle"):.0f} best={P(kick,"PassBestScore"):.1f} next={P(kick,"PassSecondScore"):.1f} aim={P(kick,"KickAimYaw"):.0f} want={P(kick,"PassPowerWant"):.0f} near={P(kick,"PassConeNear"):.0f} reds={[(round(a.get_actor_location().x),round(a.get_actor_location().y)) for a in al if a.call_method("GetTeam")==1]} one={run.get_actor_location().x:.0f},{run.get_actor_location().y:.0f} two={two.get_actor_location().x:.0f},{two.get_actor_location().y:.0f}')
g=flow(); st=[0,False]
def tick(dt):
    if st[1] or time.time()<st[0]: return
    st[1]=True
    try: st[0]=time.time()+next(g); st[1]=False
    except StopIteration: log('DONE')
    except Exception: log('BAD exception',traceback.format_exc().replace('\n',' // '))
unreal.register_slate_post_tick_callback(tick)
