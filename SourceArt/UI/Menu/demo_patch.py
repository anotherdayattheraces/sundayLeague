import json
# "Demoing" on the main menu and its drills on BP_FootballGameMode. Used once, through the editor's own tools: run(), then finish() in a separate call
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'; O='editor_toolset.toolsets.object.ObjectTools.'
MENU='/Game/Football/UI/BP_MainMenuHUD'; MODE='/Game/Football/Player/BP_FootballGameMode'; CAM='/Game/Football/Camera/BP_BroadcastCamera'
def ref(p): return {'refPath':p+'.'+p.split('/')[-1]}
def call(n,**k):
    r=execute_tool(n,json.dumps(k)); return r['returnValue'] if r and 'returnValue' in r else None
def ip(n,k): return next(p for p in n['input_pins'] if p['name'].lower()==k.lower())
def op(n,k): return next(p for p in n['output_pins'] if p['name'].lower()==k.lower())
def link(o,i): call(P+'connect_pins',output_pin=o,input_pin=i)
def cut(o,i): call(P+'break_pins',output_pin=o,input_pin=i)
def sv(p,v): call(P+'set_pin_value',pin=p['pin_id'],value=v)
def graph(b,g):
    g={'refPath':ref(b)['refPath']+':'+g}; return g,call(P+'get_node_infos',nodes=call(P+'find_nodes',graph=g,title=''))
def last(t): return t.split('|')[-1].replace(' ','').lower()
def kind(g,t):  # full name of a node type: exact match first, then by its last part
    c=call(P+'find_node_types',graph=g,type_id_filter=t.split('|')[-1],context_pins=[]); r=[i for i in c if i.lower()==t.lower()] or [i for i in c if last(i)==last(t) and not i.startswith('Class|')]
    assert r,('no type',t,c[:8]); return r[0]
def new(g,t,x,y):
    r=call(P+'create_node',graph=g,type_id=kind(g,t),pos={'x':x,'y':y}); return call(P+'get_node_infos',nodes=[r])[0]
def only(ns,t):
    r=[n for n in ns if last(n['type_id'])==t.lower() and any(p['name']=='execute' and p['connected_pins'] for p in n['input_pins'])]; assert len(r)==1,(t,len(r)); return r[0]
def fns(g):
    PEND=kind(g,'Variables|Match|State|GetRestartPending'); V='Variables|Default|'; S='Variables|Match|State|'
    now='(Utilities|Time|GetGameTimeInSeconds)'; drill=f'({V}GetDrill)'; ball=f'({S}GetBall)'
    iss=lambda *n: (lambda e: e[0] if len(e)==1 else f'(or {e[0]} {e[1]})')([f'(Utilities|String|EqualExactly(String) {drill} "{x}")' for x in n])
    return [
# who is on the pitch. Runs once, before SetupRoles
('SetupDrill',f'''(fn SetupDrill ()
  ({V}SetDrill (GameOptions|ParseOption (Variables|GameMode|GetOptionsString) "Drill"))
  (if {iss("Dribble","Pass")}
    (for a (Actor|GetAllActorsOfClass "/Game/Football/Player/BP_FootballPlayer.BP_FootballPlayer_C")
      (bind team (Class|BPFootballPlayer|GetTeam :self a))
      (bind x (.x (Transformation|GetActorLocation a)))
      (if (and (!= a ({S}GetPlayer)) (not (and (Class|BPFootballPlayer|GetIsKeeper :self a) (> x 0.0))))
        (if {iss("Dribble")}
          (if (and (and (== team 1) (> x 1500.0)) (< ({V}GetDrillCount) 3))
            ({V}SetDrillCount (+ ({V}GetDrillCount) 1))
            (else (Actor|DestroyActor a)))
          (elif (== team 1)
            (Actor|DestroyActor a)))))))'''),
# free kick (four-man wall) or penalty at the +X goal
('ShotDrill',f'''(fn ShotDrill ()
  (bind pen {iss("Penalty")})
  (bind hl ({S}GetHalfLength))
  (bind sx (- hl (select pen 1100.0 2200.0)))
  (bind sy (select pen 0.0 (select ({V}GetDrillFlip) 500.0 -500.0)))
  (bind spot (Math|Vector|MakeVector sx sy 12.0))
  (bind d (Math|Vector|Normalize2D(Vector) (Math|Vector|MakeVector (- hl sx) (- 0.0 sy) 0.0)))
  (bind dx (.x d))
  (bind dy (.y d))
  (Class|BPFootball|ResetBall {ball} spot)
  (Utilities|Array|Clear ({V}GetThrowPicked))
  (CallFunction|NearestFree self 0 spot)
  ({V}SetThrowTaker ({V}GetFreePick))
  (if (not pen)
    (for i (range 4)
      (CallFunction|NearestFree self 1 spot)
      (bind off (* (- (Math|Conversions|ToFloat(Integer) i) 1.5) 60.0))
      (bind who ({V}GetFreePick))
      (Transformation|SetActorLocation who (Math|Vector|MakeVector (+ sx (- (* dx 915.0) (* dy off))) (+ sy (+ (* dy 915.0) (* dx off))) (.z (Transformation|GetActorLocation who))) false true)))
  (for a (Actor|GetAllActorsOfClass "/Game/Football/Player/BP_FootballPlayer.BP_FootballPlayer_C")
    (bind loc (Transformation|GetActorLocation a))
    (if (Class|BPFootballPlayer|GetIsKeeper :self a)
      (if (== (Class|BPFootballPlayer|GetTeam :self a) 1)
        (Transformation|SetActorLocation a (Math|Vector|MakeVector (- hl (select pen 30.0 70.0)) 0.0 (.z loc)) false true))
      (elif (and (not (Utilities|Array|ContainsItem ({V}GetThrowPicked) a)) (select pen (> (.x loc) (- hl 2100.0)) (< (Math|Vector|Distance2D(Vector) loc spot) 950.0)))
        (Transformation|SetActorLocation a (Math|Vector|MakeVector (- hl (select pen 2200.0 900.0)) (.y loc) (.z loc)) false true)))
    (Components|Movement|StopMovementImmediately (Class|Character|GetCharacterMovement :self a))
    (Class|BPFootballPlayer|SetCurrentSpeed :self a :CurrentSpeed 0.0))
  (bind taker ({V}GetThrowTaker))
  (Transformation|SetActorLocationAndRotation taker (Math|Vector|MakeVector (- sx (* dx 240.0)) (- sy (* dy 240.0)) (.z (Transformation|GetActorLocation taker))) (Math|Rotator|MakeRotFromX d) false true)
  (Class|BPFootball|LockforRestart {ball} taker)
  (bind pc (Utilities|Casting|CastToBP_FootballPlayerController (Game|GetPlayerController 0))
    (:then
      (Class|BPFootballPlayerController|SwitchTo pc taker)
      (CallFunction|RefreshPlayer))))'''),
# puts the ball down for the set-piece drills, swapping sides each time
('StartDrill',f'''(fn StartDrill ()
  ({V}SetDrillAt {now})
  (if (not {iss("Dribble","Pass")})
    ({V}SetDrillFlip (not ({V}GetDrillFlip)))
    (CallFunction|SettlePlayers)
    (bind side (select ({V}GetDrillFlip) 1.0 -1.0))
    (Class|BPFootball|ResetBall {ball} (Math|Vector|MakeVector 0.0 (* side 100.0) 12.0))
    ({V}SetThrowTeam 0)
    (if {iss("FreeKick","Penalty")}
      (CallFunction|ShotDrill)
      (elif {iss("ThrowIn")}
      ({S}SetRestartSpot (Math|Vector|MakeVector 1500.0 (* side (- ({S}GetHalfWidth) 50.0)) 12.0))
      (CallFunction|ThrowIn)
      (else
        ({S}SetRestartSpot (Math|Vector|MakeVector (* (select {iss("Corner")} 1.0 -1.0) (- ({S}GetHalfLength) 550.0)) 0.0 12.0))
        (if {iss("GoalKick")}
          (CallFunction|GoalKick)
          (else (CallFunction|Corner))))))))'''),
# kick-off in a match, the next attempt in a drill. SettlePlayers first: a keeper kicking the ball out of the net would otherwise blast it off the centre spot
('NextPlay',f'''(fn NextPlay ()
  (CallFunction|SettlePlayers)
  (if (> (Utilities|String|Len {drill}) 0)
    ({S}SetKickoffHomeSeen ({S}GetHomeScore))
    (CallFunction|Kickoff)
    (CallFunction|StartDrill)
    (else (CallFunction|Kickoff))))'''),
# starts the next attempt when this one is over: 12 s after a set piece is taken (penalty 5 s), or 3 s after you lose the ball
('DrillTick',f'''(fn DrillTick ()
  (if (and (> (Utilities|String|Len {drill}) 0) (not ({PEND})))
    (Utilities|IsValid (Class|BPFootball|GetRestartTaker :self {ball})
      (:"Is Valid" ({V}SetDrillAt {now}))
      (:"Is Not Valid"
        (bind open {iss("Dribble","Pass")})
        (if (and open (== (Class|BPFootball|GetLastTeam :self {ball}) 0))
          ({V}SetDrillAt {now})
          (elif (> (- {now} ({V}GetDrillAt)) (select open 3.0 (select {iss("Penalty")} 5.0 12.0)))
            (CallFunction|NextPlay)))))))''')]
def run():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    m=ref(MODE); assert 'Drill' not in call(P+'list_variables',blueprint=m),'already applied'
    for n,t in(('Drill','string'),('DrillCount','int'),('DrillAt','float'),('DrillFlip','bool')): call(P+'add_variable',blueprint=m,name=n,type_name=t)
    gs={n:call(P+'add_function_graph',blueprint=m,graph_name=n) for n in('SetupDrill','ShotDrill','StartDrill','NextPlay','DrillTick')}; call(P+'compile_blueprint',blueprint=m)
    for n,code in fns(gs['DrillTick']): call(P+'write_graph_dsl',graph=gs[n],code=code)
    # BeginPlay: SetupDrill before SetupRoles, NextPlay instead of Kickoff. Tick: DrillTick first
    g,ns=graph(MODE,'EventGraph'); r=only(ns,'SetupRoles'); k=only(ns,'Kickoff'); c=only(ns,'CheckBall')
    for n,t in((r,'SetupDrill'),(c,'DrillTick')):
        z=new(g,'CallFunction|'+t,n['position']['x']-150,n['position']['y']-220); e=ip(n,'execute')
        for s in e['connected_pins']: cut(s,e['pin_id']); link(s,ip(z,'execute')['pin_id'])
        link(op(z,'then')['pin_id'],e['pin_id'])
    z=new(g,'CallFunction|NextPlay',k['position']['x'],k['position']['y']+200); e=ip(k,'execute')
    for s in e['connected_pins']: link(s,ip(z,'execute')['pin_id'])
    call(P+'delete_node',node=k['node'])
    # after a goal, and after the ball goes out
    g,ns=graph(MODE,'CheckBall'); t=[p for n in ns for p in n['input_pins'] if p['value']=='Kickoff']; assert len(t)==1,len(t); sv(t[0],'NextPlay')
    g,ns=graph(MODE,'RestartFromSpot'); e=next(n for n in ns if 'FunctionEntry' in n['node']['refPath']); first=op(e,'then')['connected_pins'][0]
    v=new(g,'Variables|Default|GetDrill',-900,-500); q=new(g,'Utilities|String|EqualExactly(String)',-700,-500); b=new(g,'Utilities|FlowControl|Branch',-450,-500); z=new(g,'CallFunction|NextPlay',-150,-600)
    link(op(v,'Drill')['pin_id'],ip(q,'A')['pin_id']); link(op(q,'ReturnValue')['pin_id'],ip(b,'Condition')['pin_id'])
    cut(op(e,'then')['pin_id'],first); link(op(e,'then')['pin_id'],ip(b,'execute')['pin_id']); link(op(b,'then')['pin_id'],first); link(op(b,'else')['pin_id'],ip(z,'execute')['pin_id'])
    call(P+'compile_blueprint',blueprint=m,warnings_as_errors=True)
    # camera: free kicks and penalties look at the goal. Corners and goal kicks (ball within 8.5 m of the goal line) keep looking infield
    # shortcut: 4400 and -0.88 assume this pitch length and an attacking kick; use the real goal position when free kicks can happen anywhere
    g,ns=graph(CAM,'RestartView'); f=[n for n in ns if any(p['value']=='0.45' for p in n['input_pins'])]; assert len(f)==1,len(f); f=f[0]; o=op(f,'ReturnValue'); x,y=f['position']['x'],f['position']['y']
    a=next(n for n in ns if last(n['type_id'])=='absolute(float)'); s=new(g,'Math|Float|SelectFloat',x+200,y+150); c=new(g,'Math|Float|InRange(Float)',x,y+250)
    link(op(a,'ReturnValue')['pin_id'],ip(c,'Value')['pin_id']); sv(ip(c,'Min'),'0'); sv(ip(c,'Max'),'4400'); sv(ip(s,'A'),'-0.88'); sv(ip(s,'B'),'0.45'); link(op(c,'ReturnValue')['pin_id'],ip(s,'bPickA')['pin_id'])
    for i in o['connected_pins']: cut(o['pin_id'],i); link(op(s,'ReturnValue')['pin_id'],i)
    call(P+'delete_node',node=f['node']); call(P+'compile_blueprint',blueprint=ref(CAM),warnings_as_errors=True)
    # menu: keyword SUB_DEMO opens the sub-menu
    m=ref(MENU)
    for n in('DemoItems','DemoLevels','DemoOptions'): call(P+'add_variable',blueprint=m,name=n,type_name='string',container_type='ARRAY')
    call(P+'compile_blueprint',blueprint=m)
    g,ns=graph(MENU,'ConfirmSelection'); e=next(n for n in ns if 'FunctionEntry' in n['node']['refPath']); first=op(e,'then')['connected_pins'][0]
    q=next(n for n in ns if any(p['value']=='QUIT' for p in n['input_pins'])); lvl=next(p for p in q['input_pins'] if p['connected_pins'])['connected_pins'][0]
    eq=new(g,'Utilities|String|EqualExactly(String)',-900,-1800); link(lvl,ip(eq,'A')['pin_id']); sv(ip(eq,'B'),'SUB_DEMO'); b=new(g,'Utilities|FlowControl|Branch',-600,-1800); link(op(eq,'ReturnValue')['pin_id'],ip(b,'Condition')['pin_id'])
    o=new(g,'CallFunction|OpenSubMenu',0,-1800); sv(ip(o,'Title'),'DEMOING')
    for i,k in enumerate(('Items','Levels','Options')): link(op(new(g,'Variables|Default|GetDemo'+k,-300,-1700+90*i),'Demo'+k)['pin_id'],ip(o,k)['pin_id'])
    cut(op(e,'then')['pin_id'],first); link(op(e,'then')['pin_id'],ip(b,'execute')['pin_id']); link(op(b,'else')['pin_id'],first); link(op(b,'then')['pin_id'],ip(o,'execute')['pin_id'])
    call(P+'compile_blueprint',blueprint=m,warnings_as_errors=True)
    return {'ok':True}
DEMOS=[('XI v. XI Demo','Match'),('Shooting Practice','Practice'),('Dribbling Practice','Match?Drill=Dribble'),('Passing Practice','Match?Drill=Pass'),('Attacking Corners','Match?Drill=Corner'),('Defending Corners','Match?Drill=DefCorner'),('Throw-ins','Match?Drill=ThrowIn'),('Goal Kicks','Match?Drill=GoalKick'),('Free Kicks','Match?Drill=FreeKick'),('Penalties','Match?Drill=Penalty')]
def finish():  # separate call: values set in the same frame as a compile are lost
    m=ref(MENU); K=['MenuItems','MenuLevels','MenuOptions']; v=json.loads(call(O+'get_properties',instance=m,properties=K))
    assert v['MenuItems'][1:3]==['XI v. XI Demo','Shooting Practice'],v
    for k,x in zip(K,('Demoing','SUB_DEMO','')): v[k][1:3]=[x]
    v.update(DemoItems=[d[0] for d in DEMOS]+['Back'],DemoLevels=['L_FootballPitch_1']*len(DEMOS)+['BACK'],DemoOptions=[d[1] for d in DEMOS]+[''])
    call(O+'set_properties',instance=m,values=json.dumps({k:[] for k in K}))  # emptied first: Unreal refuses to remove and change entries in one step
    call(O+'set_properties',instance=m,values=json.dumps(v)); got=json.loads(call(O+'get_properties',instance=m,properties=list(v))); assert got==v,got
    assert all(call(A+'is_dirty',asset_path=p) for p in(MENU,MODE,CAM))
    return {'saved':call(A+'save_assets',asset_paths=[MENU,MODE,CAM]),'values':got}
