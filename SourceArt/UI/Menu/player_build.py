import sys,os,time as _t
H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/../Career/build']
from lib import *
# Create Player screen: SG_Players, BP_CreatePlayerHUD (child of the club screen), its game mode and level. Used once, in a hidden Unreal (Career/build/run.ps1); player_patch.py connects it.
UI='/Game/Football/UI/'; CLUB=UI+'BP_CreateClubHUD'; NEW=UI+'BP_CreatePlayerHUD'; MODE=UI+'BP_CreatePlayerGameMode'; SG='/Game/Football/Save/SG_Players'; MAP='/Game/Football/Maps/L_CreatePlayer'
cls=lambda p:p+'.'+p.split('/')[-1]+'_C'
FONT='"/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField"'; WHITE='"(R=1.0,G=1.0,B=1.0,A=1.0)"'; GOLD='"(R=1.0,G=0.85,B=0.3,A=1.0)"'
G=lambda n:f'(Variables|Default|Get{n})'; S=lambda n,v:f'(Variables|Default|Set{n} {v})'
AT=lambda a,i:f'(Utilities|Array|Get(acopy) {a} {i})'; F=lambda i:AT(G('FieldValues'),i); EQ=lambda a,b:f'(Utilities|String|EqualExactly(String) {a} {b})'
def CAT(*p):
    r=p[0]
    for x in p[1:]: r=f'(Utilities|String|Append {r} {x})'
    return r
def KEY(*ks):
    r=None
    for k in ks: e=f'(Game|Player|WasInputKeyJustPressed pc "{k}")'; r=e if r is None else f'(or {r} {e})'
    return r
OPTS='(Class|GameModeBase|GetOptionsString (Game|GetGameMode))'
SLOT=f'(Utilities|String|BuildString(Integer) :AppendTo "Career_" :Prefix (select {G("Online")} "Online_" "") :InInt {G("ClubIndex")} :Suffix "")'
say=lambda t:S('Message',t)+' '+S('MessageTime','(Utilities|Time|GetGameTimeInSeconds)')
MSG=f'(if (< (- (Utilities|Time|GetGameTimeInSeconds) {G("MessageTime")}) 4.0) (HUD|DrawText self {G("Message")} {GOLD} (* W 0.6) (* H 0.9) {FONT} (* s 1.2)))'
NAME=lambda row:f'(Utilities|String|ParseIntoArray {row} "|" false)'
box=lambda c,x,y,w,h:f'(CallFunction|Box :Col {c} :DX {x} :DY {y} :W {w} :H {h} :bBuild false)'
rgb=lambda r,g,b,a=1.0:f'"(R={r},G={g},B={b},A={a})"'
KIT=rgb(0.02,0.1,0.7)
def body_(c,x,y,w,h): return f'(CallFunction|Box :Col {c} :DX {x} :DY {y} :W {w} :H {h} :bBuild true)'
def wide(c,y,w,h): return body_(c,-w/2,y,w,h)
def pair(c,off,y,w,h): return body_(c,round(-off-w,4),y,w,h)+' '+body_(c,off,y,w,h)
BUILD=f'(select {EQ(F(12),chr(34)+"Slim"+chr(34))} 0.85 (select {EQ(F(12),chr(34)+"Strong"+chr(34))} 1.2 1.0))'
FN={
# one rectangle of the figure, as fractions of its height from the top centre. bBuild = gets wider or narrower with the player's build
'Box':(f'''(fn Box (Col DX DY W H bBuild)
  (bind k (* {G("FigS")} (select bBuild {G("FigB")} 1.0)))
  (HUD|DrawRect self Col (+ {G("FigX")} (* k DX)) (+ {G("FigY")} (* {G("FigS")} DY)) (* k W) (* {G("FigS")} H)))''',['Col:LinearColor','DX:float','DY:float','W:float','H:float','bBuild:bool']),
# front view built from rectangles. X = centre, Y = top, S = height. shortcut: flat drawing, replace when there are 3D heads and bodies
'DrawPlayer':(f'''(fn DrawPlayer (X Y S)
  (bind skin (CallFunction|ColourOf :Name {F(8)})) (bind hair (CallFunction|ColourOf :Name {F(10)})) (bind boots (CallFunction|ColourOf :Name {F(13)}))
  (bind style {F(9)}) (bind face {F(11)})
  {S("FigX","X")} {S("FigY","Y")} {S("FigS","S")}
  {S("FigB",BUILD)}
  (if {EQ('style','"Afro"')} {box('hair',-0.1,0.0,0.2,0.16)})
  (if {EQ('style','"Long"')} {box('hair',-0.075,0.03,0.15,0.17)})
  {box('skin',-0.025,0.15,0.05,0.05)}
  {box('skin',-0.055,0.04,0.11,0.125)}
  {pair(KIT,0.1,0.195,0.055,0.12)} {pair('skin',0.105,0.315,0.04,0.16)}
  {wide(KIT,0.19,0.23,0.3)} {wide(rgb(0.9,0.9,0.9),0.49,0.23,0.13)}
  {pair('skin',0.03,0.62,0.06,0.1)} {pair(KIT,0.03,0.72,0.06,0.2)} {pair('boots',0.025,0.92,0.075,0.04)}
  {box(rgb(0.01,0.01,0.01),-0.032,0.092,0.014,0.01)} {box(rgb(0.01,0.01,0.01),0.018,0.092,0.014,0.01)}
  (if (not (or {EQ('style','"Bald"')} {EQ('style','"Mohawk"')})) {box('hair',-0.058,0.03,0.116,0.03)})
  (if {EQ('style','"Curly"')} {box('hair',-0.07,0.02,0.14,0.05)})
  (if {EQ('style','"Mohawk"')} {box('hair',-0.014,0.005,0.028,0.055)})
  (if {EQ('face','"Beard"')} {box('hair',-0.055,0.13,0.11,0.045)})
  (if (or {EQ('face','"Moustache"')} {EQ('face','"Goatee"')}) {box('hair',-0.026,0.122,0.052,0.01)})
  (if {EQ('face','"Goatee"')} {box('hair',-0.018,0.147,0.036,0.022)})
  (HUD|DrawText self {F(7)} {WHITE} (- X (* S 0.03)) (+ Y (* S 0.27)) {FONT} (* S 0.0035)))''',['X:float','Y:float','S:float']),
'LoadPlayers':(f'''(fn LoadPlayers ()
  (Utilities|Array|Clear {G("Players")})
  (if (SaveGame|DoesSaveGameExist "Players" 0)
    (bind p (Utilities|Casting|CastToSG_Players (SaveGame|LoadGameFromSlot "Players" 0)) (:then {S("Players","(Class|SGPlayers|GetPlayers p)")}))))''',[]),
# separate from LoadPlayers: nothing written after a cast runs
'LoadAdded':(f'''(fn LoadAdded ()
  (Utilities|Array|Clear {G("Added")})
  (if (and {EQ(G("Mode"),'"Career"')} (SaveGame|DoesSaveGameExist {SLOT} 0))
    (bind c (Utilities|Casting|CastToSG_Career (SaveGame|LoadGameFromSlot {SLOT} 0))
      (:then (bind (rows found) (Utilities|Map|Find (Class|SGCareer|GetValues c) "created"))
        (if found {S("Added",f'(Utilities|String|ParseIntoArray rows {G("Sep")} true)')})))))''',[]),
# writes the players of this career into the career's own save, keeping everything else in it
'SaveAdded':(f'''(fn SaveAdded ()
  (if (not (SaveGame|DoesSaveGameExist {SLOT} 0))
    (SaveGame|SaveGameToSlot (SaveGame|CreateSaveGameObject "/Game/Football/UI/Career/Data/SG_Career.SG_Career_C") {SLOT} 0))
  (bind c (Utilities|Casting|CastToSG_Career (SaveGame|LoadGameFromSlot {SLOT} 0))
    (:then {S("Values","(Class|SGCareer|GetValues c)")}
      (Utilities|Map|Add {G("Values")} "created" (Utilities|String|JoinStringArray {G("Added")} {G("Sep")}))
      (Class|SGCareer|SetValues :self c :Values {G("Values")})
      (bind ok (SaveGame|SaveGameToSlot c {SLOT} 0)) {S("Saved","ok")})
    (:CastFailed {S("Saved","false")})))''',[]),
'InsertPlayer':(f'''(fn InsertPlayer (Index)
  (bind row {AT(G("Players"),"Index")}) (bind who {CAT(AT(NAME("row"),0),'" "',AT(NAME("row"),1))})
  (if (>= (Utilities|Array|FindItem {G("Added")} row) 0) {say(CAT("who",'" is already in this career"'))}
    (else (bind n (Utilities|Array|Add {G("Added")} row)) (CallFunction|SaveAdded)
      {say(CAT("who",f'(select {G("Saved")} " added to your squad" " could not be saved")'))})))''',['Index:int']),
'NewPlayer':(f'''(fn NewPlayer () {S("FieldValues",G("FieldDefaults"))} {S("EditIndex",-1)} {S("CareerIdx",-1)} {S("Page",3)} {S("Tab",0)} {S("Sel",0)} {S("ListTop",0)})''',[]),
'Leave':(f'''(fn Leave ()
  (if {EQ(G("Mode"),'"Career"')}
    (if (GameOptions|HasOption {OPTS} "Dash")
      (Game|OpenLevel(byName) "L_Career" true (Utilities|String|BuildString(Integer) :AppendTo "" :Prefix "Career=" :InInt {G("ClubIndex")} :Suffix (select {G("Online")} "?Online=1" "")))
      (else (Game|OpenLevel(byName) "L_CreateClub" true (Utilities|String|BuildString(Integer) :AppendTo "PickClub" :Prefix "?Club=" :InInt {G("ClubIndex")} :Suffix (select {G("Online")} "?Online" "")))))
    (else (Game|OpenLevel(byName) "L_MainMenu"))))''',[]),
'SavePlayer':(f'''(fn SavePlayer (bFinish)
  (bind no1 (== (Utilities|String|Len (Utilities|String|Trim {F(0)})) 0)) (bind no2 (== (Utilities|String|Len (Utilities|String|Trim {F(1)})) 0))
  (if (or no1 no2)
    {S("Tab",0)} {S("Sel","(select no1 0 1)")} {say('"Please type a first name and a last name"')}
    (else
      (bind row (Utilities|String|JoinStringArray {G("FieldValues")} "|"))
      (if (>= {G("EditIndex")} 0) (Utilities|Array|SetArrayElem {G("Players")} {G("EditIndex")} row)
        (else (bind n (Utilities|Array|Add {G("Players")} row)) {S("EditIndex","n")}))
      (bind sg (Utilities|Casting|CastToSG_Players (SaveGame|CreateSaveGameObject "{cls(SG)}"))
        (:then (Class|SGPlayers|SetPlayers :self sg :Players {G("Players")})
          (bind ok (SaveGame|SaveGameToSlot sg "Players" 0)) {S("Saved","ok")}
          (if (and ok {EQ(G("Mode"),'"Career"')})
            (if (>= {G("CareerIdx")} 0) (Utilities|Array|SetArrayElem {G("Added")} {G("CareerIdx")} row)
              (else (bind m (Utilities|Array|Add {G("Added")} row)) {S("CareerIdx","m")}))
            (CallFunction|SaveAdded))
          {say(f'(select {G("Saved")} (select {EQ(G("Mode"),chr(34)+"Career"+chr(34))} "Player saved and added to your squad" "Player saved") "The player could not be saved")')}
          (if (and {G("Saved")} bFinish) (CallFunction|Leave)))))))''',['bFinish:bool']),
# ---- called by the events that replace the club screen's own pages (EVENTS)
'InitPlayer':(f'''(fn InitPlayer ()
  {S("Online",f'(GameOptions|HasOption {OPTS} "Online")')}
  {S("Mode",f'(select (GameOptions|HasOption {OPTS} "Club") "Career" "")')}
  {S("ClubIndex",f'(Utilities|String|StringToInteger (GameOptions|ParseOption {OPTS} "Club"))')}
  (CallFunction|LoadPlayers) (CallFunction|LoadAdded) (CallFunction|NewPlayer)
  (if {EQ(G("Mode"),'"Career"')} {S("Page",5)}))''',[]),
'BackPlayer':(f'''(fn BackPlayer ()
  (if (and (== {G("Page")} 3) {EQ(G("Mode"),'"Career"')}) {S("Page",5)} {S("Sel",0)} {S("ListTop",0)} (else (CallFunction|Leave))))''',[]),
'PickPage':(f'''(fn PickPage (W H)
  (bind s (/ H 1080.0)) (bind count (Utilities|Array|Length {G("Players")}))
  (CallFunction|Header :Title "ADD PLAYERS TO YOUR SQUAD" :Sub "Create a new player, or insert one you have already saved" :X (* W 0.1) :H H)
  (Utilities|Array|Clear {G("PickItems")}) (Utilities|Array|Add {G("PickItems")} "Create New Player")
  (for i (range count)
    (bind row {AT(G("Players"),"i")})
    (Utilities|Array|Add {G("PickItems")} {CAT('"Insert:   "',AT(NAME("row"),0),'" "',AT(NAME("row"),1),'"   ("',AT(NAME("row"),4),f'(select (>= (Utilities|Array|FindItem {G("Added")} row) 0) ")   -   in squad" ")")')}))
  (Utilities|Array|Add {G("PickItems")} "Back")
  (HUD|DrawText self (Utilities|String|BuildString(Integer) :AppendTo "" :Prefix "Players added to this career:   " :InInt (Utilities|Array|Length {G("Added")}) :Suffix "") {WHITE} (* W 0.6) (* H 0.27) {FONT} (* s 1.2))
  {MSG}
  (bind act (CallFunction|DoList :Items {G("PickItems")} :X (* W 0.1) :Y0 (* H 0.27) :BoxW (* W 0.44) :U s :bTyping false :MaxRows 11 :SplitRow 0 :SplitGap 0.0))
  (if (== act 0) (CallFunction|NewPlayer)
    (elif (and (> act 0) (<= act count)) (CallFunction|InsertPlayer :Index (- act 1))
      (elif (> act count) (CallFunction|GoBack)))))''',['W:float','H:float']),
'FormPage':(f'''(fn FormPage (W H)
  (bind pc (HUD|GetOwningPlayerController self)) (bind s (/ H 1080.0)) (bind x (* W 0.06)) (bind tw (/ (* W 0.5) 3.0)) (bind ty (* H 0.205))
  (bind (mx my) (Game|Player|GetMousePosition pc))
  (CallFunction|Header :Title "CREATE PLAYER" :Sub "Left / Right changes a choice, type to fill in a name.   PgUp / PgDn or LB / RB switch tabs.   * = required" :X x :H H)
  (bind turn (select {KEY("PageUp","Gamepad_LeftShoulder")} 2 (select {KEY("PageDown","Gamepad_RightShoulder")} 1 0)))
  (if (> turn 0) {S("Tab",f'(Math|Integer|%(Integer) (+ {G("Tab")} turn) 3)')} {S("Sel",0)} {S("ListTop",0)})
  (for t (range 3)
    (bind bx (+ x (* tw (Math|Conversions|ToFloat(Integer) t))))
    (CallFunction|DrawButton :X bx :Y ty :W (- tw (* s 6.0)) :H (* s 40.0) :On (== t {G("Tab")}))
    (HUD|DrawText self (select (== t 0) "PLAYER DETAILS" (select (== t 1) "APPEARANCE" "ATTRIBUTES")) {WHITE} (+ bx (* s 14.0)) (+ ty (* s 9.0)) {FONT} (* s 1.05))
    (if (and {KEY("LeftMouseButton")} (and (and (>= mx bx) (< mx (+ bx (- tw (* s 6.0))))) (and (>= my ty) (< my (+ ty (* s 40.0))))))
      {S("Tab","t")} {S("Sel",0)} {S("ListTop",0)}))
  (Utilities|Array|Clear {G("FormItems")}) (Utilities|Array|Clear {G("FormMap")})
  (for i (range (Utilities|Array|Length {G("FieldLabels")}))
    (if (== {AT(G("FieldTab"),"i")} {G("Tab")})
      (bind pick {EQ(AT(G("FieldKinds"),"i"),'"choice"')})
      (Utilities|Array|Add {G("FormItems")} {CAT(AT(G("FieldLabels"),"i"),'(select pick ":     <  " ":     ")',F("i"),'(select pick "  >" "")')})
      (Utilities|Array|Add {G("FormMap")} i)))
  (bind n (Utilities|Array|Length {G("FormMap")}))
  (Utilities|Array|Add {G("FormItems")} "SAVE PLAYER") (Utilities|Array|Add {G("FormItems")} "SAVE AND FINISH") (Utilities|Array|Add {G("FormItems")} "Back")
  (bind field {AT(G("FormMap"),f'(Math|Integer|Max(Integer) 0 (Math|Integer|Min(Integer) {G("Sel")} (- n 1)))')})
  (bind onfield (and (>= {G("Sel")} 0) (< {G("Sel")} n))) (bind choice {EQ(AT(G("FieldKinds"),"field"),'"choice"')})
  (if (and (and onfield choice) {KEY("Left","Gamepad_DPad_Left","Gamepad_LeftStick_Left")}) (CallFunction|CycleChoice :Idx field :Dir -1))
  (if (and (and onfield choice) {KEY("Right","Gamepad_DPad_Right","Gamepad_LeftStick_Right")}) (CallFunction|CycleChoice :Idx field :Dir 1))
  (CallFunction|DrawPlayer :X (* W 0.76) :Y (* H 0.29) :S (* H 0.58))
  (HUD|DrawText self {CAT(F(0),'" "',F(1),'"   "',F(4))} {WHITE} (* W 0.6) (* H 0.215) {FONT} (* s 1.4))
  {MSG}
  (bind act (CallFunction|DoList :Items {G("FormItems")} :X x :Y0 (* H 0.265) :BoxW (* W 0.5) :U (* s 0.74) :bTyping (and onfield (not choice)) :MaxRows 0 :SplitRow n :SplitGap (* s 16.0)))
  (if (and (>= act 0) (< act n))
    (bind hit {AT(G("FormMap"),"act")})
    (if {EQ(AT(G("FieldKinds"),"hit"),'"choice"')} (CallFunction|CycleChoice :Idx hit :Dir 1) (else {S("Sel","(+ act 1)")}))
    (elif (== act n) (CallFunction|SavePlayer :bFinish false)
      (elif (== act (+ n 1)) (CallFunction|SavePlayer :bFinish true)
        (elif (== act (+ n 2)) (CallFunction|GoBack))))))''',['W:float','H:float'])}
EVENTS={'InitMode':'InitPlayer','GoBack':'BackPlayer','PagePick':'PickPage','PageForm':'FormPage'}
def override(b,ev,fn,y):
    e=T(BT,'add_event',blueprint=b,event_name=ev,position=dict(x=0,y=y)); g=ref(b['refPath']+':EventGraph')
    n=T(BT,'create_node',graph=g,type_id='CallFunction|'+fn,pos=dict(x=400,y=y)); i,o=T(BT,'get_node_infos',nodes=[e]),T(BT,'get_node_infos',nodes=[n])
    outs={p['name'].lower():p['pin_id'] for p in i[0]['output_pins']}
    for p in o[0]['input_pins']:
        k={'execute':'then'}.get(p['name'].lower(),p['name'].lower())
        if k in outs: T(BT,'connect_pins',output_pin=outs[k],input_pin=p['pin_id'])
        elif k!='self': raise RuntimeError(f'{ev}: no {k} in {list(outs)}')
J='|'.join
ATTR=['Finishing','Positioning','Heading','Curl','Weak Foot','Ball Control','Dribbling','Passing','Agility','Balance','Sprint Speed','Acceleration','Strength','Jumping','Aggression']
FIELDS=[('First Name*','text',14,'',0,''),('Last Name*','text',16,'',0,''),('Age','choice',0,'21',0,J(map(str,range(16,41)))),
 ('Nationality','choice',0,'England',0,'England|Scotland|Wales|Northern Ireland|Ireland|Italy|Nigeria|Ghana|France|Spain|Germany|Portugal|Netherlands|Belgium|Poland|Brazil|Argentina|Jamaica|United States|Australia|Japan|South Korea|Morocco|Senegal|Ivory Coast|Pakistan|India|Bangladesh'),
 ('Position','choice',0,'Central midfielder',0,'Goalkeeper|Right-back|Centre-back|Left-back|Right midfielder|Central midfielder|Left midfielder|Striker'),
 ('Preferred Foot','choice',0,'Right',0,'Right|Left|Both'),('Height','choice',0,'5 ft 10 in',0,J(f'{h//12} ft {h%12} in' for h in range(62,82))),('Shirt Number (blank = automatic)','digits',2,'',0,''),
 ('Skin Tone','choice',0,'Light',1,'Pale|Light|Olive|Tan|Brown Skin|Dark'),('Hair Style','choice',0,'Short',1,'Short|Long|Curly|Afro|Mohawk|Bald'),('Hair Colour','choice',0,'Dark Brown',1,'Black|Dark Brown|Light Brown|Blonde|Ginger|Grey'),
 ('Facial Hair','choice',0,'None',1,'None|Moustache|Goatee|Beard'),('Build','choice',0,'Average',1,'Slim|Average|Strong'),('Boots','choice',0,'Black',1,'Black|White|Red|Blue|Yellow|Green|Orange')]+[(a,'choice',0,'60',2,J(map(str,range(30,100,5)))) for a in ATTR]
TINT={'Pale':(.85,.6,.48),'Light':(.72,.44,.31),'Olive':(.5,.29,.17),'Tan':(.35,.17,.085),'Brown Skin':(.17,.075,.035),'Dark':(.06,.025,.013),'Dark Brown':(.035,.015,.007),'Light Brown':(.16,.075,.03),'Blonde':(.7,.45,.13),'Ginger':(.5,.13,.025)}
import lib
_own=lib._fast
def _fast(graph,tid,pos):
    ed=unreal.BlueprintGraphEditor.get_graph_editor(graph); v=tid[21:]
    if tid.startswith('Variables|Default|') and v in INH: return (ed.add_get_member_variable_node if tid[18:21]=='Get' else ed.add_set_member_variable_node)(v)
    if tid in INHF: return ed.add_call_function_node(cls(CLUB)+':'+tid[13:])
    return _own(graph,tid,pos)
lib._fast=_fast
INH=set(); INHF={'CallFunction|'+f for f in('Header','DoList','DrawButton','CycleChoice','ColourOf')}
lib._map('KismetArrayLibrary','Utilities|Array|',Array_Get='Get(acopy)',Array_Length='Length',Array_Add='Add',Array_Clear='Clear',Array_Find='FindItem',Array_Set='SetArrayElem')
lib._map('PlayerController','Game|Player|',WasInputKeyJustPressed='WasInputKeyJustPressed')
lib._map('HUD','HUD|',DrawText='DrawText',DrawRect='DrawRect')
lib._map('KismetMathLibrary','Math|Boolean|',BooleanOR='ORBoolean',BooleanAND='ANDBoolean',Not_PreBool='NOTBoolean')
def go():
    INH.update(map(str,unreal.BlueprintEditorLibrary.list_member_variable_names(unreal.load_asset(CLUB),False)))
    unreal.EditorAssetLibrary.load_blueprint_class(CLUB); sg=make(SG,'/Script/Engine.SaveGame'); var(sg,'Players','string','ARRAY'); comp(sg); save(sg)
    b=make(NEW,cls(CLUB))
    for n in('Players','Added'): var(b,n,'string','ARRAY')
    var(b,'Values','string','MAP'); var(b,'Sep','string'); var(b,'ClubIndex','int'); var(b,'CareerIdx','int'); var(b,'Saved','bool')
    for n in('FigX','FigY','FigS','FigB'): var(b,n,'float')
    comp(b); yield 2
    for n,(c,i) in FN.items(): decl(b,n,i or ())
    comp(b); yield 4; bad=0
    for p in(SG,'/Game/Football/UI/Career/Data/SG_Career'): unreal.EditorAssetLibrary.load_blueprint_class(p)
    for n,(c,i) in FN.items():
        t=_t.time()
        try: body(b,n,c)
        except Exception as e: bad+=1; log('BAD',e)
        log('fn',n,round(_t.time()-t,1)); yield 1
    log('STAT',{k:v for k,v in STAT.items() if k!='miss'},sorted(STAT['miss'].items(),key=lambda x:-x[1])[:14])
    if bad: return
    for y,(ev,fn) in enumerate(EVENTS.items()): override(b,ev,fn,y*250)
    comp(b); yield 3
    club=unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(CLUB)); c=dict(zip(map(str,club.get_editor_property('ColourNames')),((v.r,v.g,v.b) for v in club.get_editor_property('ColourValues')))); c.update(TINT)
    k=lambda i:[f[i] for f in FIELDS]
    defaults(b,**{n:[] for n in('FieldLabels','FieldKinds','FieldMax','FieldDefaults','FieldTab','FieldOptions')})  # an inherited list cannot be resized and changed in one step
    defaults(b,Sep='\n',FieldLabels=k(0),FieldKinds=k(1),FieldMax=k(2),FieldDefaults=k(3),FieldTab=k(4),FieldOptions=k(5),ColourNames=list(c),ColourValues=[dict(r=r,g=g,b=bl,a=1) for r,g,bl in c.values()])
    save(b); yield 2
    m=make(MODE,cls(UI+'BP_CreateClubGameMode')); comp(m); yield 2; defaults(m,HUDClass=ref(cls(NEW))); save(m); yield 2
    E=unreal.EditorAssetLibrary
    if E.does_asset_exist(MAP): E.delete_asset(MAP)
    L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); assert L.new_level_from_template(MAP,'/Game/Football/Maps/L_CreateClub'); yield 3
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property('default_game_mode',E.load_blueprint_class(MODE)); assert L.save_current_level()
    d=unreal.get_default_object(E.load_blueprint_class(NEW)); log('check',len(d.get_editor_property('FieldLabels')),len(d.get_editor_property('ColourNames')),unreal.get_default_object(E.load_blueprint_class(MODE)).get_editor_property('hud_class'),w.get_name())
if __name__=='__main__': run_ticking(go)
