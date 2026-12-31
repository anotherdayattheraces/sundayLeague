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
import json
def T(name,**k):
    r=unreal.ToolsetRegistry.execute_tool('SlateInspectorToolset.SlateInspectorToolset',name,json.dumps(k))
    if str(r.error): raise RuntimeError(name+': '+str(r.error)[:300])
    v=json.loads(r.value) if r.value else None; return v.get('returnValue') if isinstance(v,dict) else v
def press(*ks):
    for k in ks: unreal.WidgetLibrary.set_focus_to_game_viewport(); T('PressKey',Key=k); yield 3
def flow():
    les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level('/Game/Football/Maps/L_MainMenu'); yield 5; les.editor_request_begin_play(); yield from wait(M); yield 30
    s=T('Snapshot',Ref='',MaxDepth=80); open(r'snap.txt','w',encoding='utf8').write(s) if 0 else None
    v=[l for l in s.split('\n') if 'iewport' in l and 'ref=' in l]; log('viewports',len(v),v[:3])
    a=g(M,'Selected'); yield from press('Down'); log('menu moves with a key',a,g(M,'Selected'))
    if g(M,'Selected')==a: log('snap',s[:1500].replace('\n',' / ')); raise RuntimeError('keys do not reach the game')
    for _ in range(3): yield from press('Down')
    yield from press('Enter','Down'); ok('Create Player highlighted',list(g(M,'MenuItems'))[g(M,'Selected')]=='Create Player'); yield from press('Enter'); yield from wait(N); yield 15
    yield from press('S','A','M','Tab','K','E','Y','S','Down','Right'); v=list(g(N,'FieldValues')); ok('typed and changed with keys',v[:3]==['Sam','Keys','22'],v[:3])
    yield from press('Gamepad_RightShoulder','Gamepad_RightShoulder'); ok('pad RB switches tabs',g(N,'Tab')==2,g(N,'Tab')); yield from press('Gamepad_DPad_Right'); ok('pad changes an attribute',list(g(N,'FieldValues'))[14]=='65',list(g(N,'FieldValues'))[14])
    yield from press('Up','Up','Up'); ok('Save Player highlighted',list(g(N,'FormItems'))[g(N,'Sel')]=='SAVE PLAYER',g(N,'Sel')); yield from press('Gamepad_FaceButton_Bottom'); yield 5; ok('pad A saves and stays',hud(N) and len(slot('Players','Players') or [])==1,g(N,'Message'))
    yield from press('Down','Enter'); yield from wait(M); ok('Save and Finish leaves',len(slot('Players','Players'))==1)
    GS.open_level(hud(M),'L_CreateClub',True,'PickClub?Online'); yield from wait(C); yield 15; yield from press('Enter'); ok('team picked',g(C,'Page')==4)
    yield from press('Down','Enter'); yield from wait(N); yield 15; ok('second button opens the list',g(N,'Page')==5 and g(N,'bOnline')); yield from press('Down','Enter'); ok('insert by key',len(g(N,'Added'))==1,g(N,'Message')); yield from press('Gamepad_FaceButton_Right'); yield from wait(C); yield 15; ok('pad B goes back to the club',g(C,'Page')==4)
    yield from press('Enter'); ok('first button still opens setup',g(C,'Page')==6); yield from press('Escape') if 0 else iter(()); do(C,'GoBack'); yield 5
    yield from press('Down','Down','Enter'); ok('third button still creates a club',g(C,'Page')==1 and g(C,'EditIndex')==-1,g(C,'Page'))
    GS.open_level(hud(C),'L_CreateClub',True,'PickClub'); yield 40; yield from wait(C); yield 15; yield from press('Enter','Down','Down','Down','Enter'); yield from wait(M); ok('fourth button still goes to the menu',True)
f=flow(); st=[0,False]
def end(): unreal.SystemLibrary.quit_editor()
def tick(dt):
    if st[1]: return
    if st[0]>0: st[0]-=1; return
    st[1]=True
    try: st[0]=next(f); st[1]=False
    except StopIteration: log('DONE'); end()
    except Exception as e: log('BAD exception',type(e).__name__,e); end()
unreal.register_slate_post_tick_callback(tick)
