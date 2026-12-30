import json
# Lobby "Begin Game" -> club choice and game setup -> online career. Used once, after lobby_patch.py: step1(), step2(), step3() in separate calls
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'
MENU,CLUB,SAVE,DATA,HUD=('/Game/Football/UI/BP_MainMenuHUD','/Game/Football/UI/BP_CreateClubHUD','/Game/Football/Save/SG_Clubs','/Game/Football/UI/Career/Data/BP_CareerData','/Game/Football/UI/Career/BP_CareerHUD')
FONT='"/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField"'; WHITE='"(R=1.0,G=1.0,B=1.0,A=1.0)"'; GOLD='"(R=1.0,G=0.85,B=0.3,A=1.0)"'
OPTS='(Class|GameModeBase|GetOptionsString (Game|GetGameMode))'
def call(n,**k):
    r=execute_tool(n,json.dumps(k)); return r['returnValue'] if r and 'returnValue' in r else None
def bp(a): return {'refPath':a+'.'+a.split('/')[-1]}
def ip(n,k): return next(p for p in n['input_pins'] if p['name'].lower()==k.lower())
def op(n,k): return next(p for p in n['output_pins'] if p['name'].lower()==k.lower())
def link(o,i): call(P+'connect_pins',output_pin=o,input_pin=i)
def cut(o,i): call(P+'break_pins',output_pin=o,input_pin=i)
def sv(p,v): call(P+'set_pin_value',pin=p['pin_id'],value=v)
def graph(a,g):
    g={'refPath':bp(a)['refPath']+':'+g}; return g,call(P+'get_node_infos',nodes=call(P+'find_nodes',graph=g,title=''))
def new(g,t,x,y):
    c=[i for i in call(P+'find_node_types',graph=g,type_id_filter=t,context_pins=[]) if i.lower()==t.lower()]
    assert c,('no type',t); r=call(P+'create_node',graph=g,type_id=c[0],pos={'x':x,'y':y}); return call(P+'get_node_infos',nodes=[r])[0]
def write(a,g,code): call(P+'write_graph_dsl',graph={'refPath':bp(a)['refPath']+':'+g},code=code)
def key(*ks):
    e=[f'(Game|Player|WasInputKeyJustPressed pc "{k}")' for k in ks]; r=e[0]
    for x in e[1:]: r=f'(or {r} {x})'
    return r
MENU_FNS={
# row 11 = Back (col 0) and Begin Game (col 1)
'LobbyConfirm':f'''(fn LobbyConfirm ()
  (bind row (Variables|Default|GetLobbyRow))
  (bind col (Variables|Default|GetLobbyCol))
  (if (and (== row 11) (== col 0))
    (Variables|Default|SetInLobby false)
    (Variables|Default|SetLobbyReady false)
    (elif (and (== row 11) (Variables|Default|GetLobbyReady))
      (Game|OpenLevel(byName) "L_CreateClub" true "PickClub?Online")
      (elif (and (!= row 11) (== col 4))
        (Variables|Default|SetLobbyReady (not (Variables|Default|GetLobbyReady)))
        (Variables|Default|SetNoticeTime -10.0)
        (else
          (Variables|Default|SetNotice (select (== row 11) "Everyone who has joined must press Ready Up first" (Utilities|String|Append (Utilities|Array|Get(acopy) (Variables|Default|GetLobbyActions) col) "  -  coming soon")))
          (Variables|Default|SetNoticeTime (Utilities|Time|GetGameTimeInSeconds)))))))''',
'LobbyMove':'''(fn LobbyMove (DRow DCol)
  (bind to (+ (Variables|Default|GetLobbyRow) DRow))
  (Variables|Default|SetLobbyRow (select (< to 0) 11 (select (> to 11) 0 to)))
  (bind row (Variables|Default|GetLobbyRow))
  (bind last (select (== row (Variables|Default|GetMySlot)) 4 1))
  (bind want (+ (Variables|Default|GetLobbyCol) DCol))
  (Variables|Default|SetLobbyCol (select (< want 0) 0 (select (> want last) last want))))''',
'DrawLobby':f'''(fn DrawLobby (W H)
  (bind pc (HUD|GetOwningPlayerController self))
  (bind (mx my) (Game|Player|GetMousePosition pc))
  (bind me (Variables|Default|GetMySlot))
  (bind ready (Variables|Default|GetLobbyReady))
  (bind s (/ H 1080.0))
  (bind bh (* H 0.048))
  (HUD|DrawText self "ONLINE CAREER LOBBY" {WHITE} (* W 0.07) (* H 0.055) {FONT} (* s 2.5))
  (HUD|DrawText self "11 player slots" {GOLD} (* W 0.07) (* H 0.125) {FONT} (* s 1.4))
  (for r (range 11)
    (bind y (+ (* H 0.19) (* (Math|Conversions|ToFloat(Integer) r) (* H 0.058))))
    (bind mine (== r me))
    (HUD|DrawRect self (Math|Color|SelectColor "(R=0.05,G=0.12,B=0.3,A=0.85)" "(R=0.01,G=0.02,B=0.06,A=0.6)" mine) (* W 0.07) y (* W 0.86) bh)
    (HUD|DrawText self (Utilities|String|BuildString(Integer) :AppendTo "" :Prefix "" :InInt (+ r 1) :Suffix (select mine (select ready ".  You (Host)  -  READY" ".  You (Host)") ".  Open slot")) (Math|Color|SelectColor {GOLD} "(R=0.7,G=0.75,B=0.7,A=1.0)" mine) (* W 0.08) (+ y (* bh 0.2)) {FONT} (* bh 0.021))
    (for c (range (select mine 5 2))
      (CallFunction|LobbyButton self (+ (* W 0.3) (* (Math|Conversions|ToFloat(Integer) c) (* W 0.126))) y (* W 0.12) bh (select (and ready (== c 4)) "Cancel Ready" (Utilities|Array|Get(acopy) (Variables|Default|GetLobbyActions) c)) r c)))
  (CallFunction|LobbyButton self (* W 0.07) (* H 0.845) (* W 0.12) bh "Back" 11 0)
  (CallFunction|LobbyButton self (* W 0.804) (* H 0.845) (* W 0.12) bh "Begin Game" 11 1)
  (HUD|DrawRect self (Math|Color|SelectColor (Math|Color|Lerp(LinearColor) "(R=1.0,G=0.8,B=0.1,A=0.0)" "(R=1.0,G=0.8,B=0.1,A=0.45)" (+ 0.5 (* 0.5 (Math|Trig|Sin(Radians) (* 3.14 (Utilities|Time|GetGameTimeInSeconds)))))) "(R=0.0,G=0.0,B=0.0,A=0.55)" ready) (* W 0.804) (* H 0.845) (* W 0.12) bh)
  (HUD|DrawText self "Begin Game" (Math|Color|SelectColor {WHITE} "(R=0.4,G=0.4,B=0.45,A=1.0)" ready) (+ (* W 0.804) (* bh 0.4)) (+ (* H 0.845) (* bh 0.2)) {FONT} (* bh 0.021))
  (Variables|Default|SetLastMouseX mx)
  (Variables|Default|SetLastMouseY my)
  (if (< (- (Utilities|Time|GetGameTimeInSeconds) (Variables|Default|GetNoticeTime)) 2.0)
    (HUD|DrawText self (Variables|Default|GetNotice) {GOLD} (* W 0.3) (* H 0.855) {FONT} (* s 1.1)))
  (HUD|DrawText self "Stick / D-pad / Arrows to choose   -   A / Enter / Click to select   -   B / Esc to go back" "(R=0.7,G=0.75,B=0.7,A=1.0)" (* W 0.07) (* H 0.925) {FONT} s)
  (if {key("Gamepad_DPad_Up","Gamepad_LeftStick_Up","Up","W")}
    (CallFunction|LobbyMove self -1 0))
  (if {key("Gamepad_DPad_Down","Gamepad_LeftStick_Down","Down","S")}
    (CallFunction|LobbyMove self 1 0))
  (if {key("Gamepad_DPad_Left","Gamepad_LeftStick_Left","Left","A")}
    (CallFunction|LobbyMove self 0 -1))
  (if {key("Gamepad_DPad_Right","Gamepad_LeftStick_Right","Right","D")}
    (CallFunction|LobbyMove self 0 1))
  (if {key("Gamepad_FaceButton_Bottom","Enter","SpaceBar")}
    (CallFunction|LobbyConfirm))
  (if {key("Gamepad_FaceButton_Right","Escape")}
    (Variables|Default|SetLobbyRow 11)
    (Variables|Default|SetLobbyCol 0)
    (CallFunction|LobbyConfirm)))''',
'ReturnToLobby':f'''(fn ReturnToLobby ()
  (if (GameOptions|HasOption {OPTS} "Lobby")
    (CallFunction|OpenSubMenu self (Variables|Default|GetOnlineItems) (Variables|Default|GetOnlineLevels) (Variables|Default|GetOnlineOptions) "ONLINE CLUB")
    (Variables|Default|SetInLobby true)))'''}
# SavedSetups holds the setups of the mode in use; OtherSetups carries the other mode's through a save
CLUB_FNS={
'LoadClubs':'''(fn LoadClubs ()
  (Variables|Default|SetOnline (GameOptions|HasOption (Class|GameModeBase|GetOptionsString (Game|GetGameMode)) "Online"))
  (Utilities|Array|Clear (Variables|Default|GetSavedClubs))
  (if (SaveGame|DoesSaveGameExist "Clubs" 0)
    (bind c (Utilities|Casting|CastToSG_Clubs (SaveGame|LoadGameFromSlot "Clubs" 0))
      (:then
        (Variables|Default|SetSavedClubs (Class|SGClubs|GetClubs c))
        (if (Variables|Default|GetOnline)
          (Variables|Default|SetSavedSetups (Class|SGClubs|GetOnlineSetups c))
          (Variables|Default|SetOtherSetups (Class|SGClubs|GetSetups c))
          (else
            (Variables|Default|SetSavedSetups (Class|SGClubs|GetSetups c))
            (Variables|Default|SetOtherSetups (Class|SGClubs|GetOnlineSetups c))))))))''',
'BackToMenu':'''(fn BackToMenu ()
  (Game|OpenLevel(byName) "L_MainMenu" true (select (Variables|Default|GetOnline) "Lobby" "")))'''}
DATA_FNS={
'PickCareer':'''(fn PickCareer (Option)
  (Variables|Default|SetNum (Utilities|String|StringToInteger Option))
  (if (and (== (Utilities|String|Len Option) 0) (SaveGame|DoesSaveGameExist "LastCareer" 0))
    (bind c (Utilities|Casting|CastToSG_Career (SaveGame|LoadGameFromSlot "LastCareer" 0))
      (:then
        (bind (n nok) (Utilities|Map|Find (Class|SGCareer|GetValues c) "index"))
        (bind (o ook) (Utilities|Map|Find (Class|SGCareer|GetValues c) "online"))
        (Variables|Default|SetNum (Utilities|String|StringToInteger n))
        (Variables|Default|SetOnline o)))))'''}
def step1():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    assert 'OnlineSetups' not in call(P+'list_variables',blueprint=bp(SAVE)),'already applied'
    dirty=[a for a in (MENU,CLUB,SAVE,DATA,HUD) if call(A+'is_dirty',asset_path=a)]
    call(P+'add_variable',blueprint=bp(SAVE),name='OnlineSetups',type_name='string',container_type='ARRAY')
    call(P+'add_variable',blueprint=bp(CLUB),name='OtherSetups',type_name='string',container_type='ARRAY')
    call(P+'add_variable',blueprint=bp(CLUB),name='bOnline',type_name='bool')
    call(P+'add_variable',blueprint=bp(DATA),name='SetupRows',type_name='string',container_type='ARRAY')
    call(P+'add_function_graph',blueprint=bp(MENU),graph_name='ReturnToLobby')
    for a in (SAVE,CLUB,DATA,MENU): call(P+'compile_blueprint',blueprint=bp(a))
    return {'ok':True,'dirty_before':dirty}
def step2():
    for g,c in MENU_FNS.items(): write(MENU,g,c)
    for g,c in CLUB_FNS.items(): write(CLUB,g,c)
    for g,c in DATA_FNS.items(): write(DATA,g,c)
    # menu: straight back into the lobby when the setup screens are left
    g,ns=graph(MENU,'EventGraph'); m=next(n for n in ns if n['type_id'].endswith('SetInputModeGameAndUI')); assert not op(m,'then')['connected_pins']
    link(op(m,'then')['pin_id'],ip(new(g,'CallFunction|ReturnToLobby',m['position']['x']+350,m['position']['y']),'execute')['pin_id'])
    # club screen: write both setup lists, swapped when online
    g,ns=graph(CLUB,'SaveClub'); s=next(n for n in ns if n['type_id'].endswith('|SetSetups')); x,y=s['position']['x'],s['position']['y']
    save=ip(s,'self')['connected_pins'][0]; before=ip(s,'execute')['connected_pins'][0]; after=op(s,'then')['connected_pins'][0]; mine=ip(s,'Setups')['connected_pins'][0]
    br=new(g,'Utilities|FlowControl|Branch',x,y-400); on=new(g,'Variables|Default|GetOnline',x-250,y-350); other=new(g,'Variables|Default|GetOtherSetups',x-250,y+250)
    cut(before,ip(s,'execute')['pin_id']); link(before,ip(br,'execute')['pin_id']); link(on['output_pins'][0]['pin_id'],ip(br,'Condition')['pin_id'])
    # the original node keeps its place in the offline branch
    cut(op(s,'then')['pin_id'],after); a2=new(g,'Class|SGClubs|SetOnlineSetups',x+300,y); link(save,ip(a2,'self')['pin_id']); link(other['output_pins'][0]['pin_id'],ip(a2,'OnlineSetups')['pin_id'])
    link(op(br,'else')['pin_id'],ip(s,'execute')['pin_id']); link(op(s,'then')['pin_id'],ip(a2,'execute')['pin_id']); link(op(a2,'then')['pin_id'],after)
    prev=op(br,'then')['pin_id']
    for i,(t,k,v) in enumerate((('Class|SGClubs|SetSetups','Setups',other['output_pins'][0]['pin_id']),('Class|SGClubs|SetOnlineSetups','OnlineSetups',mine))):
        n=new(g,t,x+300*(i+1),y-400); link(save,ip(n,'self')['pin_id']); link(v,ip(n,k)['pin_id']); link(prev,ip(n,'execute')['pin_id']); prev=op(n,'then')['pin_id']
    link(prev,after)
    # Begin game opens the online career
    g,ns=graph(CLUB,'BeginGame'); t=next(n for n in ns if n['type_id'].endswith('|BuildString(Integer)')); x,y=t['position']['x'],t['position']['y']
    se=new(g,'Utilities|String|SelectString',x-350,y+300); sv(ip(se,'A'),'?Online=1'); link(new(g,'Variables|Default|GetOnline',x-600,y+350)['output_pins'][0]['pin_id'],ip(se,'bPickA')['pin_id']); link(op(se,'ReturnValue')['pin_id'],ip(t,'Suffix')['pin_id'])
    # every club-screen title says ONLINE in that mode
    g,ns=graph(CLUB,'Header'); e=next(n for n in ns if 'FunctionEntry' in n['node']['refPath']); t=op(e,'Title'); d=t['connected_pins'][0]
    f=new(g,'Utilities|String|Append',-300,-500); pre=new(g,'Utilities|String|SelectString',-600,-500); on=new(g,'Variables|Default|GetOnline',-850,-450)
    cut(t['pin_id'],d); sv(ip(pre,'A'),'ONLINE CAREER  -  '); link(on['output_pins'][0]['pin_id'],ip(pre,'bPickA')['pin_id']); link(op(pre,'ReturnValue')['pin_id'],ip(f,'A')['pin_id']); link(t['pin_id'],ip(f,'B')['pin_id']); link(op(f,'ReturnValue')['pin_id'],d)
    return {'ok':True}
def step3():
    # career data: online careers use their own setup
    g,ns=graph(DATA,'LoadClub'); gets=[n for n in ns if n['type_id'].endswith('|GetSetups')]; assert gets
    cast=next(n for n in ns if 'CastToSG_Clubs' in n['type_id']); obj=ip(gets[0],'self')['connected_pins'][0]; nxt=op(cast,'then')['connected_pins'][0]; x,y=cast['position']['x'],cast['position']['y']
    br=new(g,'Utilities|FlowControl|Branch',x+250,y-600); ln=new(g,'Utilities|String|Len',x-250,y-500); on=new(g,'Variables|Default|GetOnline',x-500,y-500)
    ne=new(g,'Math|Conversions|ToBoolean(Integer)',x,y-500)
    link(on['output_pins'][0]['pin_id'],ip(ln,'S')['pin_id']); link(op(ln,'ReturnValue')['pin_id'],ne['input_pins'][-1]['pin_id']); link(op(ne,'ReturnValue')['pin_id'],ip(br,'Condition')['pin_id'])
    cut(op(cast,'then')['pin_id'],nxt); link(op(cast,'then')['pin_id'],ip(br,'execute')['pin_id'])
    rows=new(g,'Variables|Default|GetSetupRows',x+500,y-900)
    for n in gets:
        o=n['output_pins'][0]
        for d in o['connected_pins']: cut(o['pin_id'],d); link(rows['output_pins'][0]['pin_id'],d)
    for i,(t,b) in enumerate((('Class|SGClubs|GetOnlineSetups','then'),('Class|SGClubs|GetSetups','else'))):
        n=gets[0] if b=='else' else new(g,t,x+350,y-800); st=new(g,'Variables|Default|SetSetupRows',x+650,y-800+300*i)
        if b=='then': link(obj,ip(n,'self')['pin_id'])
        link(n['output_pins'][0]['pin_id'],ip(st,'SetupRows')['pin_id']); link(op(br,b)['pin_id'],ip(st,'execute')['pin_id']); link(op(st,'then')['pin_id'],nxt)
    # Cont. Career remembers whether the last career was online
    g,ns=graph(DATA,'KeepLast'); a=next(n for n in ns if n['type_id']=='Utilities|Map|Add'); nxt=op(a,'then')['connected_pins'][0]; b=new(g,'Utilities|Map|Add',a['position']['x'],a['position']['y']-350)
    link(ip(a,'TargetMap')['connected_pins'][0],ip(b,'TargetMap')['pin_id']); sv(ip(b,'Key'),'online'); link(new(g,'Variables|Default|GetOnline',a['position']['x']-300,a['position']['y']-250)['output_pins'][0]['pin_id'],ip(b,'Value')['pin_id'])
    cut(op(a,'then')['pin_id'],nxt); link(op(a,'then')['pin_id'],ip(b,'execute')['pin_id']); link(op(b,'then')['pin_id'],nxt)
    g,ns=graph(HUD,'Begin'); pick=next(n for n in ns if n['type_id'].endswith('|PickCareer')); keep=next(n for n in ns if n['type_id'].endswith('|KeepLast')); start=next(n for n in ns if n['type_id'].endswith('|Start'))
    x,y=keep['position']['x'],keep['position']['y']; data=ip(keep,'self')['connected_pins'][0]; url=ip(start,'OnlineOption')['connected_pins'][0]; car=ip(pick,'Option')['connected_pins'][0]
    st=new(g,'Class|BPCareerData|SetOnline',x-150,y-450); ge=new(g,'Class|BPCareerData|GetOnline',x-700,y-600); se=new(g,'Utilities|String|SelectString',x-400,y-450); ln=new(g,'Utilities|String|Len',x-900,y-400); tb=new(g,'Math|Conversions|ToBoolean(Integer)',x-650,y-400)
    link(data,ip(st,'self')['pin_id']); link(data,ip(ge,'self')['pin_id']); link(car,ip(ln,'S')['pin_id']); link(op(ln,'ReturnValue')['pin_id'],tb['input_pins'][-1]['pin_id']); link(op(tb,'ReturnValue')['pin_id'],ip(se,'bPickA')['pin_id'])
    link(url,ip(se,'A')['pin_id']); link(ge['output_pins'][0]['pin_id'],ip(se,'B')['pin_id']); link(op(se,'ReturnValue')['pin_id'],ip(st,'Online')['pin_id'])
    cut(op(pick,'then')['pin_id'],ip(keep,'execute')['pin_id']); link(op(pick,'then')['pin_id'],ip(st,'execute')['pin_id']); link(op(st,'then')['pin_id'],ip(keep,'execute')['pin_id'])
    cut(url,ip(start,'OnlineOption')['pin_id']); link(ge['output_pins'][0]['pin_id'],ip(start,'OnlineOption')['pin_id'])
    for a in (SAVE,CLUB,DATA,HUD,MENU): call(P+'compile_blueprint',blueprint=bp(a),warnings_as_errors=True)
    return {'saved':call(A+'save_assets',asset_paths=[SAVE,CLUB,DATA,HUD,MENU])}
