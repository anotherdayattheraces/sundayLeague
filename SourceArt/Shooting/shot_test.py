import unreal,time,math,traceback,os
# measures aimed shots: run in a -game session on L_FootballPitch_1?Match?Drill=Pass. Blue attacks +X, red -X.
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
W=unreal.GameplayStatics; V=unreal.Vector; P=lambda o,n:o.get_editor_property(n)
def world():
    for o in unreal.ObjectIterator(unreal.GameModeBase):
        if o.get_class().get_name()=='BP_FootballGameMode_C' and not o.get_name().startswith('Default') and o.get_world(): return o
# stick as (towards goal, across). low = straight across or leaning back, top = leaning at the goal
LOW=(-.4,.92); TOP=(.7,.71); UP=(0,1)
C=[]
for d in(18,25):
    for n,s in(('LOW',LOW),('TOP',TOP)):
        for p in(.2,.45,.55,1.0): C.append(('Shot',n,s,p,d,0,1))
for p in(.3,.8): C+=[('Shot','LOW',LOW,p,12,0,1),('Shot','TOP',TOP,p,12,0,1)]
C+=[('Shot','LOW_other_side',(-.4,-.92),.8,18,0,1),('Shot','TOP_other_side',(.7,-.71),.8,18,0,1),('Shot','ACROSS',UP,.8,18,0,1),('Shot','STRAIGHT_AT',(1,0),.8,18,0,1),('Shot','WIDE_LOW',LOW,.3,18,900,1),('Shot','WIDE_TOP',TOP,.3,18,900,1)]
C+=[('Shot','RED_LOW',LOW,.8,18,0,-1),('Shot','RED_TOP',TOP,.8,18,0,-1),('Shot','RED_LOW',LOW,.3,18,0,-1),('Shot','RED_TOP',TOP,.3,18,0,-1)]
C+=[('Shot','NOSTICK',None,.4,18,0,1),('Shot','NOSTICK',None,.9,18,0,1),('FinesseShot','FIN',TOP,.5,18,0,1),('FinesseShot','FIN',LOW,.9,18,0,1),('PowerShot','POW',TOP,.8,18,0,1),('Shot','AI',None,.4,18,0,9),('Shot','AI',None,.8,18,0,9)]
if os.environ.get('RED'): C=[c for c in C if c[6]==-1]*2
def flow():
    t=time.time()
    while time.time()-t<100 and not(world() and P(world(),'Ball') and P(world(),'Player')): yield .2
    g=world(); yield 1.5
    ball=P(g,'Ball'); blue=W.get_player_pawn(g,0); al=list(W.get_all_actors_of_class(g,blue.get_class())); pc=W.get_player_controller(g,0)
    ai=next(a for a in al if a!=blue and a.call_method('GetTeam')==0 and not P(a,'bIsKeeper')); red=ai
    goals=[o for o in W.get_all_actors_of_class(g,unreal.Actor) if o.get_class().get_name()=='BP_Goal_C']; gx=max(o.get_actor_location().x for o in goals); gy=goals[0].get_actor_location().y; log('goals',[str(o.get_actor_location()) for o in goals])
    for c in ('t.MaxFPS 60','r.ScreenPercentage 20'): unreal.SystemLibrary.execute_console_command(g,c)
    def stick(a,d):
        x,y=d or(0,0)
        if a.is_player_controlled():
            c=W.get_player_camera_manager(g,0).get_camera_rotation().yaw; f=unreal.MathLibrary.get_forward_vector(unreal.Rotator(0,0,c)); r=(-f.y,f.x); x,y=(x*r[0]+y*r[1],x*f.x+y*f.y)
        else: x,y=y,x
        a.call_method('HandleMove',(unreal.Vector2D(x,y),))
    W.set_global_time_dilation(g,2.0)
    for kind,n,s,pw,dist,wide,side in C:
        me=ai if side==9 else blue if side==1 else red; sg=-1 if side==-1 else 1; want=blue if side==9 else me
        if W.get_player_pawn(g,0)!=want: pc.possess(want)
        ai.set_editor_property('TeamId',1 if side==-1 else 0,unreal.PropertyAccessChangeNotifyMode.NEVER)
        while P(g,'bRestartPending'): yield .1
        for a in al: P(a,'BallControl').call_method('SetPossession',(False,False)); P(a,'PlayerAI').set_component_tick_enabled(False); stick(a,None)
        for i,a in enumerate(x for x in al if x!=me): a.set_actor_location(V(-4600*sg+150*i*sg,3200,92),False,True)
        x0=sg*(gx-dist*100); me.set_actor_location(V(x0,gy+wide,92),False,True); me.set_actor_rotation(unreal.Rotator(0,0,0 if sg>0 else 180),True)
        ball.call_method('ResetBall',(V(x0+45*sg,gy+wide,11.5),)); w0=W.get_time_seconds(g); kick=P(me,'Kicking'); kc=P(kick,'KickCount'); q=False; d=(s[0]*sg,s[1]) if s else None
        while W.get_time_seconds(g)-w0<2.5 and P(kick,'KickCount')==kc:
            T=W.get_time_seconds(g)-w0
            if not q: stick(me,d if T>.55 else None)
            if T>.65 and not q: kick.call_method('QueueKick',(kind,pw)); q=True; stick(me,None)
            yield 0
        if P(kick,'KickCount')==kc: log('CASE',kind,n,pw,dist,'NOKICK'); continue
        t0=W.get_time_seconds(g); prev=ball.get_actor_location(); b0=prev; top=0; hit=None; v=0
        while W.get_time_seconds(g)-t0<3.5 and not hit:
            yield 0
            b=ball.get_actor_location(); u=ball.get_velocity().length()
            near=(b-prev).length()>400
            if near: log('JUMP',n,pw,f'after={W.get_time_seconds(g)-t0:.2f}s from {prev.x:.0f},{prev.y:.0f},{prev.z:.0f} to {b.x:.0f},{b.y:.0f},{b.z:.0f} pending={P(g,"bRestartPending")} fps_dt={W.get_world_delta_seconds(g):.3f} holder={[a.get_name() for a in al if P(P(a,"BallControl"),"bHasBall")]}'); hit=None; prev=V(prev.x,prev.y,-1); break
            if b.x*sg>=gx:
                f=(gx-prev.x*sg)/max(1e-3,(b.x-prev.x)*sg); hit=(W.get_time_seconds(g)-t0,prev.y+f*(b.y-prev.y)-gy,prev.z+f*(b.z-prev.z),v)
            else: top=max(top,b.z); prev=b; v=u
        k=f'launch={P(kick,"LastKickSpeed"):.1f} loft={P(kick,"LastKickLoft"):.1f} err={P(kick,"LastKickError"):.1f} from={math.hypot(gx-b0.x*sg,b0.y-gy)/100:.0f}m'
        ball.call_method('ResetBall',(V(0,-1500,11.5),)); yield (2.5 if side==-1 else .15)
        log('CASE',kind,n,pw,dist,f't={hit[0]:.2f} y={hit[1]:.0f} height={hit[2]:.0f} peak={top:.0f} arrive={hit[3]/100:.0f}' if hit else f'NOT IN: at {prev.x:.0f},{prev.y:.0f}',k)
g=flow(); st=[0,False]
def tick(dt):
    if st[1] or time.time()<st[0]: return
    st[1]=True
    try: st[0]=time.time()+next(g); st[1]=False
    except StopIteration: log('DONE'); unreal.SystemLibrary.execute_console_command(world(),'quit')
    except Exception: log('BAD exception',traceback.format_exc().replace('\n',' // ')); unreal.SystemLibrary.execute_console_command(world(),'quit')
unreal.register_slate_post_tick_callback(tick)
