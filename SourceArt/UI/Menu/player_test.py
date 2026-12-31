import unreal
# Create Player from the menu, then inserting players into an offline and an online career. A -game run on L_MainMenu, in a copy of the project with at least one saved club
def log(*a): unreal.log('OUT '+' '.join(str(x) for x in a))
def hud(n): return next((o for o in unreal.ObjectIterator(unreal.HUD) if o.get_class().get_name()==n+'_C' and not o.get_name().startswith('Default') and o.get_owning_player_controller()),None)
ok=lambda name,c,*x: log('PASS' if c else 'BAD',name,*x)
GS=unreal.GameplayStatics; M,C,K,N='BP_MainMenuHUD','BP_CreateClubHUD','BP_CareerHUD','BP_CreatePlayerHUD'
def shot(n): unreal.SystemLibrary.execute_console_command(hud(n),'shot showui')
def wait(name):
    for _ in range(600):
        if hud(name): yield 15; return
        yield 2
    raise RuntimeError('never opened '+name)
def slot(s,k):
    return GS.load_game_from_slot(s,0).get_editor_property(k) if GS.does_save_game_exist(s,0) else None
g=lambda n,k:hud(n).get_editor_property(k)
def do(n,f,*a): return hud(n).call_method(f,a)
def key(n): k=unreal.Key(); k.import_text(n); return k
setp=lambda k,v: hud(N).set_editor_property(k,v,unreal.PropertyAccessChangeNotifyMode.NEVER)
def fill(first,last,**kw):
    v=list(g(N,'FieldValues')); v[0],v[1]=first,last
    for k,x in kw.items(): v[int(k[1:])]=x
    setp('FieldValues',v)
data=lambda f,*a:hud(K).get_editor_property('Data').call_method(f,a)
def flow():
    yield from wait(M); clubs=[list(slot('Clubs',k)) for k in('Clubs','Setups','OnlineSetups')]; old={k:dict(slot('Career_0','Values')) if slot('Career_0','Values') else {} for k in[0]}[0]
    items=list(g(M,'MenuItems')); do(M,'UpdateHover',5.0,5.0,True,items.index('Creation Zone')); do(M,'ConfirmSelection'); yield 3
    do(M,'UpdateHover',6.0,6.0,True,list(g(M,'MenuItems')).index('Create Player')); do(M,'ConfirmSelection'); yield from wait(N)
    ok('menu opens Create Player on the form',g(N,'Page')==3 and g(N,'Mode')=='' and len(g(N,'FormMap'))==8,g(N,'Page'),list(g(N,'FormItems'))[:3])
    do(N,'SavePlayer',False); ok('no name: refused',not GS.does_save_game_exist('Players',0) and 'first name' in g(N,'Message') and g(N,'Page')==3,g(N,'Message'))
    for k in('J','O','E','BackSpace','E'): do(N,'TypeKey',key(k))
    ok('typing',list(g(N,'FieldValues'))[0]=='Joe',list(g(N,'FieldValues'))[0]); do(N,'CycleChoice',2,1); do(N,'CycleChoice',14,1); do(N,'CycleChoice',14,-1); do(N,'CycleChoice',14,1); v=list(g(N,'FieldValues')); ok('choices change',(v[2],v[14])==('22','65'),v[2],v[14])
    fill('Joe','Test',i4='Striker',i7='9'); yield 5; shot(N); yield 8
    do(N,'SavePlayer',False); yield 3; ok('Save Player stays on the screen',hud(N) and g(N,'Page')==3 and len(slot('Players','Players'))==1,g(N,'Message'))
    fill('Joe','Test',i8='Dark',i9='Afro',i10='Black',i11='Beard',i12='Strong',i13='Yellow'); setp('Tab',1); yield 5; shot(N); yield 8
    setp('Tab',2); yield 5; shot(N); yield 8
    do(N,'SavePlayer',True); yield from wait(M); p=list(slot('Players','Players')); ok('Save and Finish updates the same player and leaves',len(p)==1 and '|Afro|' in p[0],p)
    GS.open_level(hud(M),'L_CreateClub',True,'PickClub'); yield from wait(C); do(C,'PickClub',0); yield 5; it=list(g(C,'PickItems')); ok('button after picking a team',it[1]=='Create or Insert Player',it); shot(C); yield 8
    do(C,'TryPlayers',0); yield 5; ok('other buttons do not open it',hud(C)); do(C,'TryPlayers',1); yield from wait(N)
    ok('career list opens',g(N,'Mode')=='Career' and g(N,'Page')==5 and not g(N,'bOnline') and len(g(N,'Added'))==0,list(g(N,'PickItems')))
    do(N,'InsertPlayer',0); ok('insert',g(N,'Message')=='Joe Test added to your squad',g(N,'Message')); do(N,'InsertPlayer',0); ok('not twice','already' in g(N,'Message') and len(g(N,'Added'))==1); yield 5; shot(N); yield 8
    do(N,'NewPlayer'); fill('Ann','Keeper',i4='Goalkeeper'); do(N,'SavePlayer',False); fill('Ann','Keeper',i4='Goalkeeper',i6='6 ft 1 in'); do(N,'SavePlayer',True); yield from wait(C)
    ok('back on the same club page',g(C,'Page')==4 and g(C,'EditIndex')==0 and not g(C,'bOnline')); new=dict(slot('Career_0','Values')); made=new.pop('created').split('\n'); ok('in the career save, once each',len(made)==2 and '6 ft 1 in' in made[1],made); ok('rest of the career save kept',new==old,len(old))
    do(C,'OpenSetup'); do(C,'BeginGame'); yield from wait(K); rows=str(data('Raw','Squad.rows')).split('\n'); ok('squad has both, free numbers',len(rows)==20 and rows[-2].startswith('Joe Test|12|ST|22|England') and rows[-1].startswith('Ann Keeper|20|GK'),rows[-2:])
    ok('attributes',data('Raw','player.12.attr1').startswith('Finishing|65\nPositioning|60') and data('Raw','player.12.attr3').count('\n')==5,data('Raw','player.12.attr3').replace('\n','/')); ok('sample players unchanged',data('Raw','player.9.role')=='Striker')
    do(K,'Open','Squad'); yield 40; shot(K); yield 8; do(K,'Open','Squad|18'); yield 40; shot(K); yield 8; do(K,'Open','Tactics'); yield 40; shot(K); yield 8
    d=data('Raw','day'); do(K,'NextDay'); ok('still saved after Continue',slot('Career_0','Values').get('created','').count('\n')==1 and data('Raw','day')!=d)
    do(K,'Act','Squad'); yield from wait(N); ok('dashboard button',g(N,'Page')==5 and len(g(N,'Added'))==2 and not g(N,'bOnline'),g(N,'Page'),list(g(N,'Added')),g(N,'bOnline')); do(N,'NewPlayer'); do(N,'GoBack'); ok('Back from the form returns to the list',g(N,'Page')==5); do(N,'GoBack'); yield from wait(K); ok('Back returns to the career',data('Raw','career.mode')=='OFFLINE CAREER')
    GS.open_level(hud(K),'L_CreateClub',True,'PickClub?Online'); yield from wait(C); do(C,'PickClub',0); yield 5; do(C,'TryPlayers',1); yield from wait(N); ok('online list starts empty',g(N,'bOnline') and len(g(N,'Added'))==0 and len(g(N,'Players'))==2)
    do(N,'InsertPlayer',1); do(N,'GoBack'); yield from wait(C); ok('back online',g(C,'bOnline') and g(C,'Page')==4); do(C,'OpenSetup'); do(C,'BeginGame'); yield from wait(K); ok('online career has only its own',data('Raw','career.mode')=='ONLINE CLUB' and data('Raw','Squad.rows').count('\n')==18 and slot('Career_0','Values')['created'].count('\n')==1)
    do(K,'Act','Squad'); yield from wait(N); ok('online list remembered',len(g(N,'Added'))==1); do(N,'InsertPlayer',0); ok('second insert keeps the first',slot('Career_Online_0','Values')['created'].count('\n')==1); do(N,'GoBack'); yield from wait(K); ok('dashboard button keeps online',data('Raw','career.mode')=='ONLINE CLUB')
    now=[list(slot('Clubs',k)) for k in('Clubs','Setups','OnlineSetups')]; ok('clubs untouched',now[0]==clubs[0])
    do(K,'Act','Fixture')
    for _ in range(300):
        if hud('BP_MatchHUD'): break
        yield 2
    ok('demo match button still works',hud('BP_MatchHUD'))
f=flow(); st=[0,False]
def end(): unreal.SystemLibrary.quit_game(next(o for o in unreal.ObjectIterator(unreal.HUD) if not o.get_name().startswith('Default')),None,unreal.QuitPreference.QUIT,True)
def tick(dt):
    if st[1]: return
    if st[0]>0: st[0]-=1; return
    st[1]=True
    try: st[0]=next(f); st[1]=False
    except StopIteration: log('DONE'); end()
    except Exception as e: log('BAD exception',type(e).__name__,e); end()
unreal.register_slate_post_tick_callback(tick)
