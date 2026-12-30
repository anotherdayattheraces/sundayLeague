import unreal,time,traceback
# opens every Demoing button from the menu in a -game run on L_MainMenu, then checks who is on the pitch, the ball and the restart
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
def find(cls,name): return [o for o in unreal.ObjectIterator(cls) if o.get_class().get_name()==name+'_C' and not o.get_name().startswith('Default') and o.get_world() and live(o)]
def live(o):
    try: return o.get_owning_player_controller() is not None if isinstance(o,unreal.HUD) else not o.is_actor_being_destroyed()
    except Exception: return False
def one(cls,name): r=find(cls,name); return r[-1] if r else None
ok=lambda name,c,*x: log('PASS' if c else 'BAD',name,*x)
def wait(f,limit=60):
    t=time.time()
    while time.time()-t<limit and not f(): yield .1
def shot(o): unreal.SystemLibrary.execute_console_command(o,'shot showui')
P=lambda o,n:o.get_editor_property(n)
menu=lambda:one(unreal.HUD,'BP_MainMenuHUD'); mode=lambda:one(unreal.GameModeBase,'BP_FootballGameMode')
keep=[]  # holds the player model in memory, so each level opens quickly
def flow():
    yield from wait(menu); yield .5; m=menu(); items=list(P(m,'MenuItems')); ok('main menu',items[:3]==['Cont. Career','Demoing','Club Career'] and 'Shooting Practice' not in items,items)
    keep.append(unreal.load_asset('/Game/Football/Player/BP_FootballPlayer')); names=None; i=0
    while names is None or i<len(names):
        m=menu(); m.call_method('UpdateHover',(5.0+i,5.0,True,1)); m.call_method('ConfirmSelection'); yield .2
        if names is None: names=list(P(m,'MenuItems'))[:-1]; ok('Demoing opens',P(m,'MenuTitle')=='DEMOING' and len(names)==10,names); shot(m); yield .3
        m.call_method('UpdateHover',(5.0+i,9.0,True,i)); m.call_method('ConfirmSelection'); yield from wait(lambda:mode() and P(mode(),"Ball") and P(mode(),"Player")); yield 1.4
        g=mode(); w=unreal.GameplayStatics; me=w.get_player_pawn(g,0); al=w.get_all_actors_of_class(g,me.get_class()); team=lambda t:[a for a in al if a.call_method('GetTeam')==t]
        ball=P(g,'Ball'); b=ball.get_actor_location(); tk=P(ball,'RestartTaker'); n=names[i]; info=(f'blue={len(team(0))} red={len(team(1))} ball=({b.x:.0f},{b.y:.0f}) taker={tk.get_name() if tk else None} me={tk==me} drill={P(g,"Drill")!r}')
        HL,HW=P(g,'HalfLength'),P(g,'HalfWidth'); full=len(team(0))==11 and len(team(1))==11; mine=bool(tk) and tk==me
        near=lambda r:sum(abs(((a.get_actor_location().x-b.x)**2+(a.get_actor_location().y-b.y)**2)**.5-r)<40 for a in team(1)); look=lambda:w.get_player_camera_manager(g,0).get_camera_rotation().get_forward_vector().x
        ok(n,{'XI v. XI Demo':full and not tk and P(g,'Drill')=='','Shooting Practice':len(al)==2 and P(g,'bPractice'),'Dribbling Practice':len(team(0))==1 and len(team(1))==4,'Passing Practice':len(team(0))==11 and len(team(1))==1,
            'Attacking Corners':full and mine and b.x>HL-100 and abs(b.y)>HW-100,'Defending Corners':full and bool(tk) and tk.call_method('GetTeam')==1 and b.x<100-HL and abs(b.y)>HW-100,'Throw-ins':full and mine and abs(b.y)>HW-100 and P(ball,'ThrowHeld'),'Goal Kicks':full and mine and P(me,'bIsKeeper') and b.x<700-HL,
            'Free Kicks':full and mine and abs(b.x-HL+2200)<60 and near(915)==4 and look()>.9,'Penalties':full and mine and abs(b.x-HL+1100)<60 and abs(b.y)<30 and sum(a.get_actor_location().x>HL-2000 for a in al)==2 and look()>.99}[n],info)
        shot(g); yield .3
        d=P(g,'Drill')
        if d in("FreeKick","Penalty"):
            P(me,"Kicking").call_method("QueueKick",("Shot",.4)); top=0; far=0; h=P(g,"HomeScore")
            for _ in range(22):
                yield .1; q=ball.get_actor_location(); far=max(far,q.x); top=max(top,ball.get_velocity().length())
                if _==11: shot(g)
            ok(f"{n}: run-up and shot",not P(ball,"RestartTaker") and top>1000,f"top={top:.0f} furthest x={far:.0f} goal={P(g,'HomeScore')>h}"); yield from wait(lambda:P(g,"bRestartPending") or P(ball,"RestartTaker"),13); yield from wait(lambda:P(ball,"RestartTaker"),4); ok(f"{n}: set up again after the shot",bool(P(ball,"RestartTaker"))); yield .3
        if d:
            open_=d in('Dribble','Pass'); held=lambda:bool(P(ball,'RestartTaker')); centre=lambda:abs(ball.get_actor_location().x)<200 and abs(ball.get_actor_location().y)<200; ready=(centre if open_ else held)
            def move(x,y,z=12):  # take the set piece, then put the ball somewhere
                if P(ball,'ThrowHeld'):
                    P(P(ball,'RestartTaker'),'Kicking').call_method('QueueKick',('ShortPass',.4)); yield from wait(lambda:not P(ball,'ThrowHeld'),4); yield .1
                ball.set_actor_location(unreal.Vector(x,y,z),False,True); yield .15
            def again(why):
                yield from wait(lambda:ready() and not P(g,'bRestartPending'),7); yield .2; b=ball.get_actor_location(); ok(f'{n}: next attempt after {why}',ready(),f'ball=({b.x:.0f},{b.y:.0f}) side={P(g,"DrillFlip")}')
            f=P(g,'DrillFlip'); yield from move(HL+60,0,60); yield from again('a goal')
            if not open_: ok(f'{n}: changes sides',P(g,'DrillFlip')!=f)
            yield from move(0,-HW-60); yield from again('going out of play')
            yield from move(*((4900,-2800) if d=='Pass' else (-1500,1500)))
            if open_: ball.call_method('SetLastTeam',(1,))
            w.set_global_time_dilation(g,4 if not open_ else 2); yield from again('losing the ball' if open_ else 'the time limit'); w.set_global_time_dilation(g,1)
        i+=1; w.open_level(g,'L_MainMenu',True,''); yield from wait(menu); yield .3
    ok('all buttons tried',i==10)
g=flow(); st=[0,False]
def end(): unreal.SystemLibrary.quit_game(menu() or mode(),None,unreal.QuitPreference.QUIT,True)
def tick(dt):
    if st[1] or time.time()<st[0]: return
    st[1]=True
    try: st[0]=time.time()+next(g); st[1]=False
    except StopIteration: log('DONE'); end()
    except Exception: log('BAD exception',traceback.format_exc().replace('\n',' // ')); end()
unreal.register_slate_post_tick_callback(tick)
