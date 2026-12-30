import json
# passes meet the runner in his stride (BPC_Kicking, BPC_BallControl, BP_FootballPlayerController). Used once, through the editor's own tools: run(), then finish() in a separate call
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'
KICK='/Game/Football/Player/BPC_Kicking'; CTRL='/Game/Football/Player/BPC_BallControl'; PC='/Game/Football/Camera/BP_FootballPlayerController'
def ref(p): return {'refPath':p+'.'+p.split('/')[-1]}
def call(n,**k):
    r=execute_tool(n,json.dumps(k)); return r['returnValue'] if r and 'returnValue' in r else None
def ip(n,k): return next(p for p in n['input_pins'] if p['name'].lower()==k.lower())
def op(n,k): return next(p for p in n['output_pins'] if p['name'].lower()==k.lower())
def link(o,i): call(P+'connect_pins',output_pin=o,input_pin=i)
def cut(o,i): call(P+'break_pins',output_pin=o,input_pin=i)
def sv(p,v): call(P+'set_pin_value',pin=p['pin_id'],value=v)
def gr(b,g): return {'refPath':ref(b)['refPath']+':'+g}
def nodes(b,g): return call(P+'get_node_infos',nodes=call(P+'find_nodes',graph=gr(b,g),title=''))
def last(t): return t.split('|')[-1].replace(' ','').lower()
def new(g,t,x,y):
    c=call(P+'find_node_types',graph=g,type_id_filter=t.split('|')[-1],context_pins=[]); r=[i for i in c if i.lower()==t.lower()] or [i for i in c if last(i)==last(t) and not i.startswith('Class|')]
    assert r,('no type',t,c[:8]); return call(P+'get_node_infos',nodes=[call(P+'create_node',graph=g,type_id=r[0],pos={'x':x,'y':y})])[0]
S='Variables|Kicking|State|'; T='Variables|Kicking|Tuning|'; D='Variables|Default|'; L='(Math|Vector|VectorLengthXY '; F='Class|BPFootballPlayer|'; B='Class|BPCBallControl|'
def eq(*n):
    e=[f'(Utilities|String|EqualExactly(String) ({S}GetQueuedType) "{x}")' for x in n]; r=e[0]
    for x in e[1:]: r=f'(or {r} {x})'
    return r
ME='(Variables|Kicking|Refs|GetPlayer)'; BC='(Variables|Kicking|Refs|GetBallControl)'
POWER=f'(Math|Float|MapRangeClamped ({S}GetQueuedPower) ({T}GetMinChargePower) 1.0 0.0 1.0)'
CODE=[
# how fast (cm/s) a ground pass should still be rolling when it reaches him
(KICK,'GroundArrive',f'''(fn GroundArrive (DistCm)
  (return (* 100.0 (+ (Math|Float|Lerp ({T}GetPassArriveNear) ({T}GetPassArriveFar) (Math|Float|Clamp(Float) (/ (- (/ DistCm 100.0) ({T}GetPassPaceNearDist)) (Math|Float|Max(Float) (- ({T}GetPassPaceFarDist) ({T}GetPassPaceNearDist)) 1.0)) 0.0 1.0)) (* ({T}GetPassPowerPace) {POWER})))))'''),
(KICK,'ComputeLaunchSpeed',f'''(fn ComputeLaunchSpeed (UseDist DistCm Loft TopSpin ArriveCmS ShotCmS)
  (if (< UseDist 0.5)
    (return ShotCmS)
    (elif (<= Loft 3.0)
      (bind speed (CallFunction|GroundPassSpeed self DistCm (select (Variables|Kicking|State|GetDistPacedPass) ({D}GetMeetSpeed) ArriveCmS)))
      (return speed)
      (else
        (bind lofted (CallFunction|SolveLoftedSpeed self DistCm Loft TopSpin))
        (return lofted)))))'''),
(KICK,'PlanRun',f'''(fn PlanRun ()
  (bind loc (Transformation|GetActorLocation ({S}GetLockTarget)))
  (bind vel (Transformation|GetVelocity ({S}GetLockTarget)))
  (bind sp {L}vel))
  ({S}SetThroughAnchorLoc loc)
  ({D}SetMeetPt loc)
  ({D}SetMeetVel vel)
  ({D}SetMeetLag 0.0)
  ({D}SetMeetT 1.0)
  (bind pl (Utilities|Casting|CastToBP_FootballPlayer ({S}GetLockTarget))
    (:then
      (if ({S}GetThroughPass)
        (bind team ({F}GetTeam :self pl))
        (bind atk (select (== team 0) 0.0 180.0))
        (bind off (select (> sp 150.0) (Math|Rotator|NormalizeAxis (- (.yaw (Math|Rotator|MakeRotFromX vel)) atk)) 0.0))
        (bind aoff (Math|Float|Absolute(Float) off))
        ({D}SetMeetYaw (+ (+ atk ({D}GetTryOff)) (* off (select (<= aoff 60.0) 1.0 (/ (- 180.0 aoff) (* 2.0 (Math|Float|Max(Float) 1.0 aoff)))))))
        (bind jog (Math|Float|Max(Float) sp ({F}GetJogSpeed :self pl)))
        (bind v (Math|Float|Lerp jog (Math|Float|Max(Float) jog ({F}GetSprintSpeed :self pl)) {POWER}))
        (bind yaw ({D}GetMeetYaw))
        (bind dir (Math|Vector|MakeVector (Math|Trig|Cos(Degrees) yaw) (Math|Trig|Sin(Degrees) yaw) 0.0))
        (bind gain (- v sp))
        ({D}SetMeetLag (+ (/ (* gain gain) 900.0) (* 0.9 (- sp (Math|Vector|DotProduct vel dir)))))
        ({D}SetMeetVel (Math|Vector|MakeVector (* v (.x dir)) (* v (.y dir)) 0.0))))))'''),
# finds when ball and runner reach the same place, for the run in MeetVel. Each pass of the loop gets closer
(KICK,'SolveMeet',f'''(fn SolveMeet ()
  (bind loc (Transformation|GetActorLocation ({S}GetLockTarget)))
  (bind thr ({S}GetThroughPass))
  (bind ground {eq("ShortPass","ThroughBall","DrivenPass")})
  (bind ball ({B}GetBallLoc {BC}))
  (bind run ({D}GetMeetVel))
  (bind rs (Math|Float|Max(Float) 1.0 {L}run)))
  (for i (range 8)
    (bind go (Math|Float|Max(Float) 0.0 (- (* 0.94 ({D}GetMeetT)) (/ ({D}GetMeetLag) rs))))
    ({D}SetMeetPt (Math|Vector|MakeVector (Math|Float|Clamp(Float) (+ (.x loc) (* (.x run) go)) -4900.0 4900.0) (Math|Float|Clamp(Float) (+ (.y loc) (* (.y run) go)) -3250.0 3250.0) (.z loc)))
    (bind ahead (/ (select (> rs 150.0) 30.0 0.0) rs))
    ({D}SetTryLoc (Math|Vector|MakeVector (+ (.x ({D}GetMeetPt)) (* (.x run) ahead)) (+ (.y ({D}GetMeetPt)) (* (.y run) ahead)) (.z loc)))
    (bind dx (- (.x ({D}GetTryLoc)) (.x ball)))
    (bind dy (- (.y ({D}GetTryLoc)) (.y ball)))
    (bind dist (Math|Float|Max(Float) 100.0 (Math|Float|Sqrt (+ (* dx dx) (* dy dy)))))
    (if ground
      (bind base (CallFunction|GroundArrive self dist))
      (bind least (+ 350.0 (/ (+ (* (.x run) dx) (* (.y run) dy)) dist)))
      ({D}SetMeetSpeed (select {eq("DrivenPass")} 1500.0 (Math|Float|Max(Float) (select thr 600.0 base) (select (> rs 150.0) least 0.0))))
      (bind arrive ({D}GetMeetSpeed))
      (bind launch (CallFunction|GroundPassSpeed self dist arrive))
      ({D}SetMeetT (/ dist (* 0.48 (+ launch arrive))))
      (else
        ({D}SetMeetT (* 0.04 (Math|Float|Sqrt dist)))))))'''),
# where ball and runner meet. MeetVel = the run he should make, MeetPt = where he will be, MeetT = when, ThroughAnchorLoc = where to aim
# A through ball goes straight on towards goal; it is angled up to 30 degrees only if an opponent blocks that lane
(KICK,'ThroughAnchor',f'''(fn ThroughAnchor ()
  (bind loc (Transformation|GetActorLocation ({S}GetLockTarget)))
  (bind vel (Transformation|GetVelocity ({S}GetLockTarget)))
  (bind thr ({S}GetThroughPass))
  (bind ball ({B}GetBallLoc {BC}))
  (bind mine (Transformation|GetActorLocation {ME}))
  ({D}SetTryOff 0.0)
  ({D}SetTryBest 100000.0)
  ({D}SetBestOff 0.0)
  (if thr
    (for i (range 5)
      ({D}SetTryOff (select (== i 0) 0.0 (select (== i 1) 15.0 (select (== i 2) -15.0 (select (== i 3) 30.0 -30.0)))))
      (CallFunction|PlanRun self)
      (CallFunction|SolveMeet self)
      (CallFunction|PassLaneRisk self mine ({D}GetTryLoc))
      (bind score (+ ({S}GetLaneRiskAcc) (* 0.05 (Math|Float|Absolute(Float) ({D}GetTryOff)))))
      (if (< score ({D}GetTryBest))
        ({D}SetTryBest score)
        ({D}SetBestOff ({D}GetTryOff))))
    ({D}SetTryOff ({D}GetBestOff)))
  (CallFunction|PlanRun self)
  (if (or thr {eq("ShortPass","ThroughBall","DrivenPass")})
    (CallFunction|SolveMeet self)
    ({S}SetThroughAnchorLoc (Math|Vector|MakeVector (- (.x ({D}GetTryLoc)) (- (.x ball) (.x mine))) (- (.y ({D}GetTryLoc)) (- (.y ball) (.y mine))) (.z loc)))
    (else
      (bind lead (Math|Float|Min(Float) ({T}GetPassLeadTime) (/ (Math|Vector|Distance2D(Vector) loc mine) ({T}GetPassBallSpeed))))
      ({S}SetThroughAnchorLoc (Math|Vector|MakeVector (+ (.x loc) (* (.x vel) lead)) (+ (.y loc) (* (.y vel) lead)) (.z loc))))))'''),
# tells the receiver to hold his run (RunOn), or to come and meet the ball
(KICK,'BriefReceiver',f'''(fn BriefReceiver ()
  (bind pl (Utilities|Casting|CastToBP_FootballPlayer ({S}GetLockTarget))
    (:then
      (bind bc ({F}GetBallControl :self pl))
      (bind moving (> {L}(Transformation|GetVelocity pl)) 250.0))
      (bind free (> ({B}GetNearestOpponentDist bc) 350.0))
      ({B}SetTakeDown :self bc :TakeDown (and (not (Utilities|String|Contains ({S}GetQueuedType) "Cross")) (or moving free)))
      (if (or ({S}GetThroughPass) (and (and moving free) {eq("ShortPass","DrivenPass")}))
        (bind run ({D}GetMeetVel))
        (bind pt ({D}GetMeetPt))
        (bind t ({D}GetMeetT))
        ({B}SetRunVel :self bc :RunVel run)
        ({B}SetRunFrom :self bc :RunFrom (Math|Vector|MakeVector (- (.x pt) (* (.x run) t)) (- (.y pt) (* (.y run) t)) (.z pt)))
        ({B}SetReceiveAdj :self bc :ReceiveAdj 0.0)
        ({B}SetRunOn :self bc :RunOn true)
        (else
          ({B}SetReceiveAdj :self bc :ReceiveAdj (select (< ({B}GetNearestOpponentDist bc) 400.0) 550.0 300.0)))))))'''),
(KICK,'PrepPassAccuracy',f'''(fn PrepPassAccuracy (KickType)
  (bind s (CallFunction|SituationError self))
  ({S}SetRandA (* ({S}GetRandA) (+ 1.0 s)))
  ({S}SetRandB (* ({S}GetRandB) (+ 1.0 s)))
  (CallFunction|SteadyShot self KickType)
  (bind scale (* ({T}GetLockedPassErrorScale) (select (Utilities|String|Contains KickType "Through") 0.5 1.0)))
  (Utilities|IsValid ({S}GetLockTarget)
    (:"Is Valid"
      (if (or (Utilities|String|Contains KickType "Pass") (Utilities|String|Contains KickType "Through"))
        ({S}SetRandA (* ({S}GetRandA) scale))
        ({S}SetRandB (* ({S}GetRandB) scale))
        ({S}SetRandC (* ({S}GetRandC) scale))))))'''),
# keeps his line and pace, with small corrections only, so the ball drops into his stride
(CTRL,'RunOnPass',f'''(fn RunOnPass ()
  (bind run ({D}GetRunVel))
  (bind rs (Math|Float|Max(Float) 1.0 {L}run)))
  (bind ux (/ (.x run) rs))
  (bind uy (/ (.y run) rs))
  (bind me (Variables|BallControl|State|GetPlayerLoc))
  (bind pt ({D}GetPlanPt))
  (bind dx (- (.x pt) (.x me)))
  (bind dy (- (.y pt) (.y me)))
  (bind along (+ (* dx ux) (* dy uy)))
  (bind pl (Variables|BallControl|Refs|GetPlayer))
  ({D}SetFaceBall false)
  (Variables|BallControl|State|SetAutoReceiveYaw (.yaw (Math|Rotator|MakeRotFromX (Math|Vector|MakeVector (+ (- dx (* along ux)) (* ux (+ 120.0 (Math|Float|Max(Float) 0.0 along)))) (+ (- dy (* along uy)) (* uy (+ 120.0 (Math|Float|Max(Float) 0.0 along)))) 0.0))))
  (Variables|BallControl|State|SetAutoReceiveSpeed (Math|Float|Clamp(Float) (/ (- along 10.0) (Math|Float|Max(Float) 0.2 ({D}GetPlanT))) (* 0.85 rs) (Math|Float|Min(Float) (* 1.15 rs) ({F}GetSprintSpeed :self pl))))
  ({F}SetBallSteerActive :self pl :bBallSteerActive false))'''),
# taking control of a player used to stop him dead (Unreal resets movement on Possess), so his speed is put back
(PC,'KeepSpeed','''(fn KeepSpeed ()
  (bind now (Utilities|Casting|CastToCharacter (Pawn|GetControlledPawn))
    (:then
      (Pawn|Input|AddMovementInput now (Math|Vector|Normalize2D(Vector) (Variables|Default|GetSwitchVel)))
      (Class|MovementComponent|SetVelocity :self (Class|Character|GetCharacterMovement :self now) :Velocity (Variables|Default|GetSwitchVel))
      (bind old (Utilities|Casting|CastToCharacter (Variables|Switch|State|GetOldPawn))
        (:then
          (Class|MovementComponent|SetVelocity :self (Class|Character|GetCharacterMovement :self old) :Velocity (Variables|Default|GetOldVel)))))))'''),
(PC,'SwitchTo','''(fn SwitchTo (Target)
  (Variables|Switch|State|SetOldPawn (Pawn|GetControlledPawn))
  (Utilities|IsValid Target
    (:"Is Valid"
      (if (!= Target (Variables|Switch|State|GetOldPawn))
        (Variables|Switch|State|SetHandOverController (Pawn|GetController Target))
        (Variables|Default|SetSwitchVel (Transformation|GetVelocity Target))
        (Variables|Default|SetOldVel (Transformation|GetVelocity (Variables|Switch|State|GetOldPawn)))
        (Pawn|Possess self Target)
        (bind kicking (Class|BPFootballPlayer|GetKicking :self Target))
        (Variables|Switch|State|SetLastKickCount (Class|BPCKicking|GetKickCount :self kicking))
        (Class|BPCKicking|SetKickQueued :self kicking :bKickQueued false)
        (Class|BPCKicking|SetWindup :self kicking :bWindup false)
        (Utilities|IsValid (Variables|Switch|State|GetHandOverController)
          (:"Is Valid"
            (Pawn|Possess (Variables|Switch|State|GetHandOverController) (Variables|Switch|State|GetOldPawn))
            (CallFunction|KeepSpeed self))
          (:"Is Not Valid"
            (Pawn|SpawnDefaultController (Variables|Switch|State|GetOldPawn))
            (CallFunction|KeepSpeed self)))))))''')]
def run():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    k,c,p=ref(KICK),ref(CTRL),ref(PC); assert 'MeetPt' not in call(P+'list_variables',blueprint=k),'already applied'
    for b,n,t in((k,'MeetPt','Vector'),(k,'MeetVel','Vector'),(k,'MeetT','float'),(k,'MeetSpeed','float'),(k,'MeetYaw','float'),(k,'MeetLag','float'),(k,'BestOff','float'),(c,'RunOn','bool'),(p,'SwitchVel','Vector'),(p,'OldVel','Vector')): call(P+'add_variable',blueprint=b,name=n,type_name=t)
    g=call(P+'add_function_graph',blueprint=k,graph_name='GroundArrive'); call(P+'add_function_param',graph=g,param_name='DistCm',param_type='float',input_param=True); call(P+'add_function_param',graph=g,param_name='ArriveCmS',param_type='float',input_param=False)
    for b,n in((c,'RunOnPass'),(k,'PlanRun'),(k,'SolveMeet'),(p,'KeepSpeed')): call(P+'add_function_graph',blueprint=b,graph_name=n)
    for b in(c,k,p): call(P+'compile_blueprint',blueprint=b)
    for b,n,code in CODE: call(P+'write_graph_dsl',graph=gr(b,n),code=code)
    # StartAutoReceive clears RunOn; UpdatePassRun picks RunOnPass or RunToPlan
    g=gr(CTRL,'StartAutoReceive'); n=next(n for n in nodes(CTRL,'StartAutoReceive') if last(n['type_id'])=='settakedown'); z=new(g,'Variables|Default|SetRunOn',n['position']['x']+100,n['position']['y']+200); o=op(n,'then')
    for i in o['connected_pins']: cut(o['pin_id'],i); link(op(z,'then')['pin_id'],i)
    link(o['pin_id'],ip(z,'execute')['pin_id'])
    g=gr(CTRL,'UpdatePassRun'); n=next(n for n in nodes(CTRL,'UpdatePassRun') if last(n['type_id'])=='runtoplan'); x,y=n['position']['x'],n['position']['y']; e=ip(n,'execute')
    b=new(g,'Utilities|FlowControl|Branch',x,y); r=new(g,'Variables|Default|GetRunOn',x-200,y+150); z=new(g,'CallFunction|RunOnPass',x+300,y-150); s=e['connected_pins'][0]; cut(s,e['pin_id']); link(s,ip(b,'execute')['pin_id'])
    link(op(r,'RunOn')['pin_id'],ip(b,'Condition')['pin_id']); link(op(b,'then')['pin_id'],ip(z,'execute')['pin_id']); link(op(b,'else')['pin_id'],e['pin_id'])
    # PlanReceive: on a held run, use the closest approach of ball and runner instead of the first point he could reach
    g=gr(CTRL,'PlanReceive'); f=[n for n in nodes(CTRL,'PlanReceive') if last(n['type_id'])=='setplanfound' and ip(n,'PlanFound')['connected_pins']]; assert len(f)==2,len(f)
    for n in f:
        x,y=n['position']['x'],n['position']['y']+250; i=ip(n,'PlanFound'); s=i['connected_pins'][0]; r=new(g,'Variables|Default|GetRunOn',x-500,y); l=new(g,'Variables|Default|GetPlanLoose',x-500,y+100); t=new(g,'Math|Boolean|NOTBoolean',x-350,y); o=new(g,'Math|Boolean|ORBoolean',x-200,y); a=new(g,'Math|Boolean|ANDBoolean',x-80,y)
        link(op(r,'RunOn')['pin_id'],t['input_pins'][0]['pin_id']); link(t['output_pins'][0]['pin_id'],ip(o,'A')['pin_id']); link(op(l,'PlanLoose')['pin_id'],ip(o,'B')['pin_id']); cut(s,i['pin_id']); link(s,ip(a,'A')['pin_id']); link(o['output_pins'][0]['pin_id'],ip(a,'B')['pin_id']); link(a['output_pins'][0]['pin_id'],i['pin_id'])
    # AssistPass: the lead is already in ThroughAnchorLoc; being off the stick direction costs more when choosing a team-mate
    ns=nodes(KICK,'AssistPass'); n=[n for n in ns if last(n['type_id'])=='selectfloat' and not ip(n,'A')['connected_pins'] and ip(n,'B')['connected_pins']]; assert len(n)==1; i=ip(n[0],'B'); cut(i['connected_pins'][0],i['pin_id']); sv(i,'0.0')
    n=[n for n in ns if last(n['type_id'])=='makeliteralfloat' and ip(n,'Value')['value']=='6.0']; assert len(n)==1; sv(ip(n[0],'Value'),'20.0')
    for b in(c,k,p): call(P+'compile_blueprint',blueprint=b,warnings_as_errors=True)
    return {'ok':True}
def finish(): return {'saved':call(A+'save_assets',asset_paths=[KICK,CTRL,PC])}
