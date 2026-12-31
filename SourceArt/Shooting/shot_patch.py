import json
# four aimed shots for the normal Shot (BPC_Kicking.ShotStyle). Used once, through the editor's own tools: step1(), step2(), step3() in separate calls
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'; O='editor_toolset.toolsets.object.ObjectTools.'; K='/Game/Football/Player/BPC_Kicking'
B={'refPath':K+'.BPC_Kicking'}
VALS={'ShotTopLean':0.26,'ShotHalfPower':0.5,'ShotDriveMin':27.0,'ShotDriveMax':33.0,'ShotPlaceMin':15.0,'ShotPlaceMax':20.0,'ShotTopHeight':195.0,'ShotLowMaxLoft':3.0}
def call(n,**k):
    r=execute_tool(n,json.dumps(k)); return r['returnValue'] if r and 'returnValue' in r else None
def ip(n,k): return next(p for p in n['input_pins'] if p['name'].lower()==k.lower())
def op(n,k): return next(p for p in n['output_pins'] if p['name'].lower()==k.lower())
def link(o,i): call(P+'connect_pins',output_pin=o,input_pin=i)
def cut(o,i): call(P+'break_pins',output_pin=o,input_pin=i)
S='Variables|Kicking|State|Get'; T='Variables|Default|Get'; R='Variables|Kicking|Refs|Get'
CODE=f'''(fn ShotStyle (KickType Power BaseYaw DistCm SpeedMPS Loft)
  (bind me ({R}Player))
  (if (and (and (Pawn|IsPlayerControlled me) (Utilities|String|EqualExactly(String) KickType "Shot")) (or ({S}QueuedAim) (Class|BPFootballPlayer|GetStickInput me)))
    ; lean: 1 = stick straight at the goal, 0 = straight up or down the screen, -1 = straight back
    (bind lean (* (Math|Trig|Cos(Degrees) ({S}KickAimYaw)) (select (== (Class|BPFootballPlayer|GetTeamId me) 0) 1.0 -1.0)))
    (bind top (> lean ({T}ShotTopLean)))
    (bind half ({T}ShotHalfPower))
    (bind drive (>= Power half))
    (bind s (Math|Float|Clamp(Float) (select drive (/ (- Power half) (- 1.0 half)) (/ (- Power 0.15) (- half 0.15))) 0.0 1.0))
    (bind ball (Class|BPCBallControl|GetBall ({R}BallControl)))
    ; the aim was worked out from the player: aim again from the ball, or it goes wide by the ball's offset
    (bind yaw ({S}LockYaw))
    (bind target (+ (Transformation|GetActorLocation me) (* (Math|Vector|GetForwardVector (Math|Rotator|MakeRotator 0.0 0.0 yaw)) DistCm)))
    (bind path (- target (Transformation|GetActorLocation ball)))
    (bind out (+ (.yaw (Math|Rotator|MakeRotFromX path)) (- BaseYaw yaw)))
    (bind d (Math|Float|Max(Float) (Math|Vector|VectorLengthXY path) 300.0))
    ; placed shots get a little more pace from beyond 18 m so they still arrive
    (bind pace (select drive (Math|Float|Lerp ({T}ShotDriveMin) ({T}ShotDriveMax) s) (+ (Math|Float|Lerp ({T}ShotPlaceMin) ({T}ShotPlaceMax) s) (* 0.0035 (Math|Float|Max(Float) 0.0 (- d 1800.0))))))
    ; keeps the attribute and random speed effects of the original shot
    (bind v (* pace (/ SpeedMPS (Math|Float|Lerp FMIN FMAX Power))))
    (bind k (Class|BPFootball|GetAirDragK ball))
    (bind cm (* v 100.0))
    (bind g (+ 980.0 (* (* (Class|BPFootball|GetMagnusK ball) FTOP) cm)))
    ; same height formula as ShapeFinesse: the launch angle that arrives at this height, with drag and dip
    (bind drop (* (/ g (* 2.0 (* k (* cm cm)))) (- (/ (- (Math|Float|Exp (* 2.0 (* k d))) 1.0) (* 2.0 k)) d)))
    (bind angle (Math|Trig|Atan2(Degrees) (+ (- (select top ({T}ShotTopHeight) 20.0) 11.0) drop) d))
    (bind wobble (* 2.0 ({S}RandB)))
    (if top
      (return out (/ v (Math|Trig|Cos(Degrees) angle)) (+ angle wobble))
      (else (return out v (Math|Float|Max(Float) 0.0 (+ wobble (select drive (Math|Float|Min(Float) angle ({T}ShotLowMaxLoft)) 0.0))))))
    (else (return BaseYaw SpeedMPS Loft))))'''
def nodes(g): return call(P+'get_node_infos',nodes=call(P+'find_nodes',graph={'refPath':B['refPath']+':'+g},title=''))
def last(n): return n['type_id'].split('|')[-1]
def step1():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    assert 'ShotTopLean' not in str(call(P+'list_variables',blueprint=B)),'already applied'; dirty=call(A+'is_dirty',asset_path=K)
    for n in VALS: call(P+'add_variable',blueprint=B,name=n,type_name='float'); call(P+'set_variable_instance_editable',blueprint=B,variable_name=n,instance_editable=True)
    g=call(P+'add_function_graph',blueprint=B,graph_name='ShotStyle')
    for n,t,i in [('KickType','string',True)]+[(x,'float',True) for x in('Power','BaseYaw','DistCm','SpeedMPS','Loft')]+[('OutYaw','float',False),('OutSpeed','float',False),('OutLoft','float',False)]: call(P+'add_function_param',graph=g,param_name=n,param_type=t,input_param=i)
    call(P+'compile_blueprint',blueprint=B); return {'dirty_before':dirty}
def step2():
    code=CODE
    for a,m in(('FMIN','K_MinSpeed'),('FMAX','K_MaxSpeed'),('FTOP','K_TopSpin')): code=code.replace(a,f'''(Utilities|Map|Find (Variables|Kicking|Profiles|Get{m.replace("_","")}) KickType)''')
    call(P+'write_graph_dsl',graph={'refPath':B['refPath']+':ShotStyle'},code=code)
    ns=nodes('ExecuteKick'); by={last(n):n for n in ns}; shape,kick,ls,ll=by['ShapeFinesse'],by['KickBall'],by['SetLastKickSpeed'],by['SetLastKickLoft']
    entry=next(n for n in ns if 'FunctionEntry' in n['node']['refPath'])
    m=call(P+'create_node',graph={'refPath':B['refPath']+':ExecuteKick'},type_id='CallFunction|ShotStyle',pos={'x':kick['position']['x']-350,'y':300}); m=call(P+'get_node_infos',nodes=[m])[0]
    cut(op(shape,'then')['pin_id'],ip(kick,'execute')['pin_id']); link(op(shape,'then')['pin_id'],ip(m,'execute')['pin_id']); link(op(m,'then')['pin_id'],ip(kick,'execute')['pin_id'])
    link(op(entry,'KickType')['pin_id'],ip(m,'KickType')['pin_id'])
    speed=ip(kick,'SpeedMPS')['connected_pins'][0]; loft=op(shape,'OutLoft')['pin_id']; yaw=op(shape,'OutYaw'); turn=yaw['connected_pins']
    for a,b in(('Power',ip(shape,'Power')['connected_pins'][0]),('DistCm',ip(shape,'DistCm')['connected_pins'][0]),('SpeedMPS',speed),('Loft',loft),('BaseYaw',yaw['pin_id'])): link(b,ip(m,a)['pin_id'])
    for t in turn: cut(yaw['pin_id'],t); link(op(m,'OutYaw')['pin_id'],t)
    for n,p,old,new in((kick,'SpeedMPS',speed,'OutSpeed'),(kick,'LoftDegrees',loft,'OutLoft'),(ls,'LastKickSpeed',speed,'OutSpeed'),(ll,'LastKickLoft',loft,'OutLoft')): cut(old,ip(n,p)['pin_id']); link(op(m,new)['pin_id'],ip(n,p)['pin_id'])
    call(P+'compile_blueprint',blueprint=B,warnings_as_errors=True); return {'ok':True}
def step3():
    d=call(P+'get_default_object',blueprint=B); call(O+'set_properties',instance=d,values=json.dumps(VALS)); got=call(O+'get_properties',instance=d,properties=list(VALS)); got=json.loads(got) if isinstance(got,str) else got
    assert all(abs(got[k]-v)<1e-3 for k,v in VALS.items()),got; assert call(A+'is_dirty',asset_path=K); return {'saved':call(A+'save_assets',asset_paths=[K]),'values':got}
