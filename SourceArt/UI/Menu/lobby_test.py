import unreal
# drives the online career lobby in a -game run on L_MainMenu, by calling the menu's own functions
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
def hud(): return next((o for o in unreal.ObjectIterator(unreal.HUD) if o.get_class().get_name()=='BP_MainMenuHUD_C' and not o.get_name().startswith('Default') and o.get_owning_player_controller()),None)
ok=lambda name,c,*x: log('PASS' if c else 'BAD',name,*x)
def flow():
    for _ in range(300):
        if hud(): break
        yield 2
    yield 40; m=hud(); g=m.get_editor_property; at=lambda:(g('LobbyRow'),g('LobbyCol')); mv=lambda r,c:m.call_method('LobbyMove',(r,c)); go=lambda:m.call_method('ConfirmSelection'); act=lambda:m.call_method('LobbyConfirm')
    def shot(): unreal.SystemLibrary.execute_console_command(m,'shot showui')
    m.call_method('UpdateHover',(5.0,5.0,True,list(g('MenuItems')).index('Online Club'))); go(); yield 5
    ok('Online Club opens',g('MenuTitle')=='ONLINE CLUB' and g('MenuItems')[0]=='Host Online Career'); go(); yield 5
    ok('Host Online Career opens the lobby',g('bInLobby') and at()==(0,0)); yield 10; shot(); yield 10
    for want in((0,1),(0,2),(0,3),(0,4),(0,4)): mv(0,1); ok('right on own slot',at()==want,at())
    act(); ok('ready on',g('bLobbyReady')); yield 5; shot(); yield 10
    act(); ok('ready off',not g('bLobbyReady')); act()
    mv(1,0); ok('another slot has only two buttons',at()==(1,1),at()); mv(0,1); ok('no third button there',at()==(1,1),at())
    act(); ok('Create Player notice','Create Player' in g('Notice'),g('Notice')); mv(0,-1); act(); ok('Invite Friend notice','Invite Friend' in g('Notice'),g('Notice')); yield 5; shot(); yield 10
    for _ in range(9): mv(1,0)
    ok('slot 11 reached',at()==(10,0),at()); mv(1,0); ok('Back below slot 11',at()==(11,0),at()); mv(1,0); ok('wraps to slot 1',at()==(0,0),at()); mv(-1,0); ok('wraps up to Back',at()==(11,0),at())
    act(); yield 5; ok('Back returns to Online Club, ready cleared',not g('bInLobby') and not g('bLobbyReady') and g('MenuTitle')=='ONLINE CLUB'); shot(); yield 10
    m.call_method('UpdateHover',(6.0,6.0,True,1)); go(); ok('Join Online Career unchanged','Join Online Career' in g('Notice') and not g('bInLobby'),g('Notice'))
    m.call_method('UpdateHover',(7.0,7.0,True,2)); go(); ok('Back to main menu unchanged',not g('bInSubMenu') and 'Online Club' in list(g('MenuItems')))
g=flow(); st=[0,False]
def tick(dt):
    if st[1]: return
    if st[0]>0: st[0]-=1; return
    st[1]=True
    try: st[0]=next(g); st[1]=False
    except StopIteration: log('DONE'); unreal.SystemLibrary.quit_game(hud(),None,unreal.QuitPreference.QUIT,True)
    except Exception as e: log('BAD exception',e); unreal.SystemLibrary.quit_game(hud(),None,unreal.QuitPreference.QUIT,True)
unreal.register_slate_post_tick_callback(tick)
