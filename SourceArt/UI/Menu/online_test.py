import unreal
# lobby -> Begin Game -> club choice and setup -> online career, in a -game run on L_MainMenu (copy of the project with at least one saved club)
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
def hud(n): return next((o for o in unreal.ObjectIterator(unreal.HUD) if o.get_class().get_name()==n+'_C' and not o.get_name().startswith('Default') and o.get_owning_player_controller()),None)
ok=lambda name,c,*x: log('PASS' if c else 'BAD',name,*x)
GS=unreal.GameplayStatics; M,C,K='BP_MainMenuHUD','BP_CreateClubHUD','BP_CareerHUD'
def shot(h): unreal.SystemLibrary.execute_console_command(h,'shot showui')
def wait(name):
    for _ in range(600):
        if hud(name): return
        yield 2
    raise RuntimeError('never opened '+name)
def clubs(): c=GS.load_game_from_slot('Clubs',0); return [list(c.get_editor_property(k)) for k in('Clubs','Setups','OnlineSetups')]
val=lambda k:hud(K).get_editor_property('Data').call_method('Read',(k,))
online=lambda:hud(K).get_editor_property('Data').get_editor_property('Online')
def lobby():
    m=hud(M); g=m.get_editor_property; m.call_method('LobbyMove',(-1,0)); m.call_method('LobbyMove',(0,1))
    return m,g
def flow():
    yield from wait(M); yield 40; m=hud(M); g=m.get_editor_property; before=clubs()
    m.call_method('UpdateHover',(5.0,5.0,True,list(g('MenuItems')).index('Online Club'))); m.call_method('ConfirmSelection'); yield 3; m.call_method('ConfirmSelection'); yield 3
    ok('lobby opens',g('bInLobby')); lobby(); ok('Begin Game reached with the pad moves',(g('LobbyRow'),g('LobbyCol'))==(11,1),g('LobbyRow'),g('LobbyCol'))
    m.call_method('LobbyConfirm'); yield 20; ok('not ready: stays, with a message',hud(M)==m and 'Ready Up' in g('Notice') and not g('bLobbyReady'),g('Notice')); shot(m); yield 10
    m.call_method('LobbyMove',(1,0)); 
    for _ in range(3): m.call_method('LobbyMove',(0,1))
    ok('Ready Up reached',(g('LobbyRow'),g('LobbyCol'))==(0,4)); m.call_method('LobbyConfirm'); ok('ready',g('bLobbyReady')); t=unreal.SystemLibrary.get_game_time_in_seconds
    for phase in(0.5,1.5):
        for _ in range(400):
            if abs(t(m)%2-phase)<0.12: break
            yield 0
        shot(m); yield 8
    m.call_method('LobbyMove',(-1,0)); ok('Begin Game selected',(g('LobbyRow'),g('LobbyCol'))==(11,1)); m.call_method('LobbyConfirm')
    yield from wait(C); yield 20; c=hud(C); q=c.get_editor_property; ok('club choice opens online',q('Page')==5 and q('bOnline')); shot(c); yield 10
    c.call_method('GoBack'); yield from wait(M); yield 20; m=hud(M); g=m.get_editor_property; ok('Back returns to the lobby',g('bInLobby') and g('MenuTitle')=='ONLINE CLUB' and not g('bLobbyReady'))
    m.call_method('LobbyMove',(-1,0)); m.call_method('LobbyConfirm'); ok('Back leaves the lobby',not g('bInLobby') and g('MenuItems')[0]=='Host Online Career'); m.call_method('ConfirmSelection'); yield 2
    for _ in range(4): m.call_method('LobbyMove',(0,1))
    m.call_method('LobbyConfirm'); m.call_method('LobbyMove',(-1,0)); m.call_method('LobbyConfirm'); yield from wait(C); yield 20; c=hud(C); q=c.get_editor_property
    c.call_method('PickClub',(0,)); c.call_method('OpenSetup'); ok('setup page',q('Page')==6); want=list(q('SetupValues'))
    for i in(4,4,11): c.call_method('CycleSetup',(i,1))
    want=list(q('SetupValues')); yield 5; shot(c); yield 10; c.call_method('BeginGame'); yield from wait(K); yield 40
    ok('online career opens',online()=='1' and val('career.mode')=='ONLINE CLUB',online(),val('career.mode')); now=clubs()
    ok('online setup saved apart',now[2][0]=='|'.join(want) and now[0]==before[0] and now[1]==before[1],now[2]); d=val('career.date'); ok('career uses the online start date',('Jan' in d)==('January' in want[4]),want[4],d); shot(hud(K)); yield 10
    hud(K).call_method('Open',('Exit',)); yield from wait(M); yield 20; m=hud(M); ok('Exit goes to the main menu',not m.get_editor_property('bInLobby')); m.call_method('ConfirmSelection'); yield from wait(K); yield 30
    ok('Cont. Career reopens it online',online()=='1' and val('career.date')==d,val('career.date'))
    GS.open_level(hud(K),'L_CreateClub',True,'PickClub'); yield from wait(C); yield 20; c=hud(C); q=c.get_editor_property; ok('offline setup is not online',not q('bOnline')); c.call_method('PickClub',(0,)); c.call_method('OpenSetup'); mine=list(q('SetupValues')); ok('offline setup unchanged',mine!=want,mine[4]); c.call_method('BeginGame'); yield from wait(K); yield 30
    ok('offline career opens',online()=='' and val('career.mode')=='OFFLINE CAREER',val('career.date')); ok('offline save keeps the online setup',clubs()[2]==now[2])
    hud(K).call_method('Open',('Exit',)); yield from wait(M); yield 20; hud(M).call_method('ConfirmSelection'); yield from wait(K); yield 30; ok('Cont. Career reopens it offline',online()=='')
g=flow(); st=[0,False]
def end(): unreal.SystemLibrary.quit_game(next(o for o in unreal.ObjectIterator(unreal.HUD) if not o.get_name().startswith('Default')),None,unreal.QuitPreference.QUIT,True)
def tick(dt):
    if st[1]: return
    if st[0]>0: st[0]-=1; return
    st[1]=True
    try: st[0]=next(g); st[1]=False
    except StopIteration: log('DONE'); end()
    except Exception as e: log('BAD exception',e); end()
unreal.register_slate_post_tick_callback(tick)
