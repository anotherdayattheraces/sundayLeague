import json
# Online career lobby on the main menu: Online Club -> Host Online Career. Used once, through the editor's own tools: run(), then finish() in a separate call
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'; O='editor_toolset.toolsets.object.ObjectTools.'
MENU='/Game/Football/UI/BP_MainMenuHUD'; M={'refPath':MENU+'.BP_MainMenuHUD'}
FONT='"/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField"'; WHITE='"(R=1.0,G=1.0,B=1.0,A=1.0)"'; GOLD='"(R=1.0,G=0.85,B=0.3,A=1.0)"'
def call(n,**k):
    r=execute_tool(n,json.dumps(k)); return r['returnValue'] if r and 'returnValue' in r else None
def ip(n,k): return next(p for p in n['input_pins'] if p['name'].lower()==k.lower())
def op(n,k): return next(p for p in n['output_pins'] if p['name'].lower()==k.lower())
def link(o,i): call(P+'connect_pins',output_pin=o,input_pin=i)
def cut(o,i): call(P+'break_pins',output_pin=o,input_pin=i)
def sv(p,v): call(P+'set_pin_value',pin=p['pin_id'],value=v)
def graph(g):
    g={'refPath':M['refPath']+':'+g}; return g,call(P+'get_node_infos',nodes=call(P+'find_nodes',graph=g,title=''))
def new(g,t,x,y):
    c=[i for i in call(P+'find_node_types',graph=g,type_id_filter=t,context_pins=[]) if i.lower()==t.lower() or i.split('|')[-1].replace(' ','').lower()==t.split('|')[-1].lower()]
    assert c,('no type',t); r=call(P+'create_node',graph=g,type_id=c[0],pos={'x':x,'y':y}); return call(P+'get_node_infos',nodes=[r])[0]
def key(*ks):
    e=[f'(Game|Player|WasInputKeyJustPressed pc "{k}")' for k in ks]; r=e[0]
    for x in e[1:]: r=f'(or {r} {x})'
    return r
FNS=[
('LobbyConfirm',[],'''(fn LobbyConfirm ()
  (bind col (Variables|Default|GetLobbyCol))
  (if (== (Variables|Default|GetLobbyRow) 11)
    (Variables|Default|SetInLobby false)
    (Variables|Default|SetLobbyReady false)
    (elif (== col 4)
      (Variables|Default|SetLobbyReady (not (Variables|Default|GetLobbyReady)))
      (else
        (Variables|Default|SetNotice (Utilities|String|Append (Utilities|Array|Get(acopy) (Variables|Default|GetLobbyActions) col) "  -  coming soon"))
        (Variables|Default|SetNoticeTime (Utilities|Time|GetGameTimeInSeconds))))))'''),
('LobbyMove',['DRow:int','DCol:int'],'''(fn LobbyMove (DRow DCol)
  (bind to (+ (Variables|Default|GetLobbyRow) DRow))
  (Variables|Default|SetLobbyRow (select (< to 0) 11 (select (> to 11) 0 to)))
  (bind row (Variables|Default|GetLobbyRow))
  (bind last (select (== row 11) 0 (select (== row (Variables|Default|GetMySlot)) 4 1)))
  (bind want (+ (Variables|Default|GetLobbyCol) DCol))
  (Variables|Default|SetLobbyCol (select (< want 0) 0 (select (> want last) last want))))'''),
('LobbyButton',['X:float','Y:float','BW:float','BH:float','Label:string','Row:int','Col:int'],f'''(fn LobbyButton (X Y BW BH Label Row Col)
  (bind pc (HUD|GetOwningPlayerController self))
  (bind (mx my) (Game|Player|GetMousePosition pc))
  (bind click (Game|Player|WasInputKeyJustPressed pc "LeftMouseButton"))
  (bind hit (and (and (>= mx X) (< mx (+ X BW))) (and (>= my Y) (< my (+ Y BH)))))
  (if (and hit (or click (or (!= mx (Variables|Default|GetLastMouseX)) (!= my (Variables|Default|GetLastMouseY)))))
    (Variables|Default|SetLobbyRow Row)
    (Variables|Default|SetLobbyCol Col))
  (CallFunction|DrawButton self X Y BW BH (and (== (Variables|Default|GetLobbyRow) Row) (== (Variables|Default|GetLobbyCol) Col)))
  (HUD|DrawText self Label {WHITE} (+ X (* BH 0.4)) (+ Y (* BH 0.2)) {FONT} (* BH 0.021))
  (if (and hit click)
    (CallFunction|LobbyConfirm)))'''),
('DrawLobby',['W:float','H:float'],f'''(fn DrawLobby (W H)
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
    (CallFunction|LobbyConfirm)))''')]
def run():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    assert 'LobbyRow' not in call(P+'list_variables',blueprint=M),'already applied'
    for n,t in(('LobbyRow','int'),('LobbyCol','int'),('MySlot','int'),('bInLobby','bool'),('bLobbyReady','bool')): call(P+'add_variable',blueprint=M,name=n,type_name=t)
    call(P+'add_variable',blueprint=M,name='LobbyActions',type_name='string',container_type='ARRAY')
    gs=[]
    for n,ps,code in FNS:
        g=call(P+'add_function_graph',blueprint=M,graph_name=n); gs.append((g,code))
        for p in ps: a,t=p.split(':'); call(P+'add_function_param',graph=g,param_name=a,param_type=t,input_param=True)
    call(P+'compile_blueprint',blueprint=M)
    for g,code in gs: call(P+'write_graph_dsl',graph=g,code=code)
    # the lobby replaces the button list while it is open
    g,ns=graph('EventGraph'); d=[n for n in ns if n['type_id'].endswith('|DrawBackdrop') and op(n,'then')['connected_pins']]; assert len(d)==1,len(d); d=d[0]; x,y=d['position']['x'],d['position']['y']
    nxt=op(d,'then')['connected_pins'][0]; br=new(g,'Utilities|FlowControl|Branch',x,y-500); v=new(g,'Variables|Default|GetInLobby',x-250,y-400); dl=new(g,'CallFunction|DrawLobby',x+300,y-500)
    cut(op(d,'then')['pin_id'],nxt); link(op(d,'then')['pin_id'],ip(br,'execute')['pin_id']); link(v['output_pins'][0]['pin_id'],ip(br,'Condition')['pin_id'])
    link(op(br,'then')['pin_id'],ip(dl,'execute')['pin_id']); link(op(br,'else')['pin_id'],nxt)
    for k in 'WH': link(ip(d,k)['connected_pins'][0],ip(dl,k)['pin_id'])
    # keyword LOBBY in a *Levels slot opens it
    g,ns=graph('ConfirmSelection'); e=next(n for n in ns if 'FunctionEntry' in n['node']['refPath']); first=op(e,'then')['connected_pins'][0]
    q=next(n for n in ns if any(p['value']=='QUIT' for p in n['input_pins'])); lvl=next(p for p in q['input_pins'] if p['connected_pins'])['connected_pins'][0]
    eq=new(g,'Utilities|String|EqualExactly(String)',-900,-1300); link(lvl,ip(eq,'A')['pin_id']); sv(ip(eq,'B'),'LOBBY'); br=new(g,'Utilities|FlowControl|Branch',-600,-1300); link(op(eq,'ReturnValue')['pin_id'],ip(br,'Condition')['pin_id'])
    cut(op(e,'then')['pin_id'],first); link(op(e,'then')['pin_id'],ip(br,'execute')['pin_id']); link(op(br,'else')['pin_id'],first); prev=op(br,'then')['pin_id']
    for i,(k,val) in enumerate((('Variables|Default|SetInLobby','true'),('Variables|Default|SetLobbyRow','0'),('Variables|Default|SetLobbyCol','0'))):
        s=new(g,k,-300+260*i,-1300); sv(next(p for p in s['input_pins'] if p['name'].lower() not in('execute','self')),val); link(prev,ip(s,'execute')['pin_id']); prev=op(s,'then')['pin_id']
    call(P+'compile_blueprint',blueprint=M,warnings_as_errors=True)
    return {'ok':True}
def finish():  # separate call: values set in the same frame as a compile are lost
    v=json.loads(call(O+'get_properties',instance=M,properties=['OnlineItems','OnlineLevels'])); assert v['OnlineItems'][0]=='Host Online Career',v
    v['OnlineLevels'][0]='LOBBY'; call(O+'set_properties',instance=M,values=json.dumps({'OnlineLevels':v['OnlineLevels'],'LobbyActions':['Invite Friend','Create Player','Edit Player','Edit Settings','Ready Up']}))
    v=json.loads(call(O+'get_properties',instance=M,properties=['OnlineItems','OnlineLevels','LobbyActions','MySlot'])); assert v['OnlineLevels'][0]=='LOBBY' and len(v['LobbyActions'])==5,v
    assert call(A+'is_dirty',asset_path=MENU); return {'saved':call(A+'save_assets',asset_paths=[MENU]),'values':v}
