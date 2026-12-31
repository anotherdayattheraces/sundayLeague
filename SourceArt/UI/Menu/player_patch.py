import json
# Connects the Create Player screen (player_build.py) to the main menu, the club screen and the careers. Used once, through the editor's own tools: step1(), step2(), step3() in separate calls
P='editor_toolset.toolsets.blueprint.BlueprintTools.'; A='editor_toolset.toolsets.asset.AssetTools.'; O='editor_toolset.toolsets.object.ObjectTools.'
MENU,CLUB,DATA,HUD=('/Game/Football/UI/BP_MainMenuHUD','/Game/Football/UI/BP_CreateClubHUD','/Game/Football/UI/Career/Data/BP_CareerData','/Game/Football/UI/Career/BP_CareerHUD')
NEW=['/Game/Football/Save/SG_Players','/Game/Football/UI/BP_CreatePlayerHUD','/Game/Football/UI/BP_CreatePlayerGameMode','/Game/Football/Maps/L_CreatePlayer']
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
def last(n): return n['type_id'].split('|')[-1]
def after(g,n,t,dy=250):  # put a new step right after step n
    e=op(n,'then'); nxt=e['connected_pins'][0]; m=new(g,t,n['position']['x']+200,n['position']['y']+dy)
    cut(e['pin_id'],nxt); link(e['pin_id'],ip(m,'execute')['pin_id']); link(op(m,'then')['pin_id'],nxt); return m
OPTS='(Class|GameModeBase|GetOptionsString (Game|GetGameMode))'
G=lambda n:f'(Variables|Default|Get{n})'; AT=lambda a,i:f'(Utilities|Array|Get(acopy) {a} {i})'
def CAT(*p):
    r=p[0]
    for x in p[1:]: r=f'(Utilities|String|Append {r} {x})'
    return r
INT=lambda n,a='""',b='""':f'(Utilities|String|BuildString(Integer) :AppendTo "" :Prefix {a} :InInt {n} :Suffix {b})'
CLUB_FNS={
'TryPlayers':f'''(fn TryPlayers (Activated)
  (if (and (Utilities|String|EqualExactly(String) {G("Mode")} "Pick") (== Activated 1))
    (Game|OpenLevel(byName) "L_CreatePlayer" true {INT(G("EditIndex"),'"Club="',f'(select {G("Online")} "?Online" "")')})))''',
# "?Club=<n>" after PickClub reopens that club's page: the way back from Create Player
'InitMode':f'''(fn InitMode ()
  (Variables|Default|SetEditIndex -1)
  (Variables|Default|SetMode (select (GameOptions|HasOption {OPTS} "EditClub") "Edit" (select (GameOptions|HasOption {OPTS} "PickClub") "Pick" "")))
  (CallFunction|LoadClubs)
  (if (> (Utilities|String|Len {G("Mode")}) 0)
    (Variables|Default|SetPage 5)
    (Variables|Default|SetSel 0)
    (bind club (Utilities|String|StringToInteger (GameOptions|ParseOption {OPTS} "Club")))
    (if (and (GameOptions|HasOption {OPTS} "Club") (Utilities|Array|IsValidIndex {G("SavedClubs")} club))
      (CallFunction|PickClub :Index club))))'''}
HUD_FN=f'''(fn Act (To)
  (bind pc (HUD|GetOwningPlayerController self))
  (if (Utilities|String|EqualExactly(String) To "Fixture")
    (Input|SetInputModeGameOnly pc false)
    (Game|OpenLevel(byName) "L_FootballPitch_1" true "Match")
    (elif (Utilities|String|EqualExactly(String) To "Squad")
      (Game|OpenLevel(byName) "L_CreatePlayer" true {INT(f'(Class|BPCareerData|GetClubIndex {G("Data")})','"Club="',f'(select (> (Utilities|String|Len (Class|BPCareerData|GetOnline {G("Data")})) 0) "?Dash=1?Online" "?Dash=1")')}))))'''
put=lambda k,v:f'(CallFunction|Put :Key {CAT("base",chr(34)+k+chr(34))} :Value {v})'
c=lambda i:AT('c',i)
NL=G('Sep')
# player fields, in the order of the Create Player screen: 0 first name 1 last name 2 age 3 nationality 4 position 5 foot 6 height 7 shirt number 8-13 looks 14-28 attributes
DATA_FN=f'''(fn AddCreated ()
  (bind made (CallFunction|Rows :Key "created"))
  (for i (range (Utilities|Array|Length made))
    (bind c (Utilities|String|ParseIntoArray {AT("made","i")} "|" false))
    (if (Utilities|Array|IsValidIndex c 28)
      (bind want (Utilities|String|StringToInteger {c(7)}))
      (Variables|Default|SetNum (select (< want 1) 20 want))
      (for t (range 99)
        (bind (x taken) (Utilities|Map|Find {G("Values")} {INT(G("Num"),'"player."','".best"')}))
        (if taken (Variables|Default|SetNum (+ (Math|Integer|%(Integer) {G("Num")} 99) 1))))
      (bind base {INT(G("Num"),'"player."','"."')})
      (bind p (Math|Integer|Max(Integer) 0 (Utilities|Array|FindItem {G("PosNames")} {c(4)})))
      (bind code {AT(G("PosCodes"),"p")})
      (bind who {CAT(c(0),'" "',c(1))})
      (bind squad (CallFunction|Raw :Key "Squad.rows"))
      (CallFunction|Put :Key "Squad.rows" :Value {CAT("squad",NL,"who",INT(G("Num"),'"|"','"|"'),"code",'"|"',c(2),'"|"',c(3),'"|100%|"')})
      {put("name","who")} {put("role",c(4))} {put("line",CAT(c(2),'" years old  ·  "',c(5),'"-footed"'))} {put("shirt",f"(Utilities|String|ToUpper {c(1)})")}
      {put("best",CAT('","',"code",'","'))} {put("can",AT(G("PosCan"),"p"))} {put("mood",'"good"')} {put("note",'"Created player, new to the squad"')} {put("goals",'"0"')}
      {put("deal",CAT('"Squad role|New signing"',NL,'"Height|"',c(6),NL,'"Preferred foot|"',c(5)))}
      {put("stats1",CAT('"0|Played"',NL,'"0|Goals"',NL,'"0|Assists"'))} {put("stats2",CAT('"0|Shots"',NL,'"0|On target"',NL,'"—|Passes"'))}
      {put("mind",'"Playing time|New to the squad|0.6|info"')}
      (for a (range 15)
        (bind key {CAT("base",INT("(+ (/ a 5) 1)",'"attr"'))})
        (bind sofar (CallFunction|Raw :Key key))
        (CallFunction|Put :Key key :Value {CAT("sofar",AT(G("AttrNames"),"a"),'"|"',AT("c","(+ a 14)"),NL)})))))'''
LISTS={'PosNames':['Goalkeeper','Right-back','Centre-back','Left-back','Right midfielder','Central midfielder','Left midfielder','Striker'],'PosCodes':['GK','RB','CB','LB','RM','CM','LM','ST'],'PosCan':['',',RM,RWB,',',DM,',',LM,LWB,',',RW,RB,RWB,',',DM,AM,',',LW,LB,LWB,',',LW,RW,AM,'],
 'AttrNames':['Finishing','Positioning','Heading','Curl','Weak foot','Ball control','Dribbling','Passing','Agility','Balance','Sprint speed','Acceleration','Strength','Jumping','Aggression']}
def step1():
    if call('EditorToolset.EditorAppToolset.IsPIERunning'): return {'stopped':'a game is playing'}
    assert 'PosNames' not in call(P+'list_variables',blueprint=bp(DATA)),'already applied'
    for a in NEW: assert call(A+'exists',path=a),a
    dirty=[a for a in (MENU,CLUB,DATA,HUD) if call(A+'is_dirty',asset_path=a)]
    for n in LISTS: call(P+'add_variable',blueprint=bp(DATA),name=n,type_name='string',container_type='ARRAY')
    call(P+'add_function_graph',blueprint=bp(DATA),graph_name='AddCreated')
    g=call(P+'add_function_graph',blueprint=bp(CLUB),graph_name='TryPlayers'); call(P+'add_function_param',graph=g,param_name='Activated',param_type='int',input_param=True)
    for a in (DATA,CLUB): call(P+'compile_blueprint',blueprint=bp(a))
    return {'ok':True,'dirty_before':dirty}
def step2():
    for g,c_ in CLUB_FNS.items(): write(CLUB,g,c_)
    write(HUD,'Act',HUD_FN); write(DATA,'AddCreated',DATA_FN)
    g,ns=graph(DATA,'Start'); after(g,next(n for n in ns if last(n)=='LoadCareer'),'CallFunction|AddCreated')
    # club page after a team is picked: a second button. The two buttons below it move down one
    g,ns=graph(CLUB,'PageDone'); by={n['node']['refPath']:n for n in ns}; src=lambda p:by[p['connected_pins'][0]['node']['refPath']]
    add=next(n for n in ns if n['type_id']=='Utilities|Array|Add'); ls=next(n for n in ns if last(n)=='DoList')
    for br in [n for n in ns if last(n)=='Branch']:
        eq=src(ip(br,'Condition'))
        for p in eq['input_pins']:
            if p['connected_pins'] and last(src(p))=='Select':
                lit=ip(src(ip(src(p),'Option 1')),'Value'); sv(lit,str(int(lit['value'])+1))
    m=after(g,add,'Utilities|Array|Add'); link(ip(add,'TargetArray')['connected_pins'][0],ip(m,'TargetArray')['pin_id']); sv(ip(m,'NewItem'),'Create or Insert Player')
    t=after(g,ls,'CallFunction|TryPlayers'); link(op(ls,'Activated')['pin_id'],ip(t,'Activated')['pin_id'])
    # a value change alone does not mark an asset as changed
    g,ns=graph(MENU,'LobbyMove'); call(P+'delete_node',node=new(g,'Utilities|FlowControl|Branch',0,-600)['node'])
    for a in (CLUB,DATA,HUD,MENU): call(P+'compile_blueprint',blueprint=bp(a),warnings_as_errors=True)
    return {'ok':True}
def props(a,ns):
    r=call(O+'get_properties',instance=bp_cdo(a),properties=ns); return json.loads(r) if isinstance(r,str) else r
def bp_cdo(a): return call(P+'get_default_object',blueprint=bp(a))
def step3():
    m=props(MENU,['CreateItems','CreateLevels']); i=m['CreateItems'].index('Create Player'); lv=m['CreateLevels']; lv[i]='L_CreatePlayer'; call(O+'set_properties',instance=bp_cdo(MENU),values=json.dumps({'CreateLevels':lv}))
    call(O+'set_properties',instance=bp_cdo(DATA),values=json.dumps(LISTS))
    ph=props(DATA,['Placeholder'])['Placeholder']; n=len(ph); assert n>100 and 'Squad.action' not in ph,n; ph['Squad.action']='Create or insert player'; call(O+'set_properties',instance=bp_cdo(DATA),values=json.dumps({'Placeholder':ph}))
    got=props(DATA,['Placeholder','PosCan','AttrNames']); assert len(got['Placeholder'])==n+1 and len(got['PosCan'])==8 and len(got['AttrNames'])==15,'defaults not kept'
    assert props(MENU,['CreateLevels'])['CreateLevels'][i]=='L_CreatePlayer'
    ed=[CLUB,DATA,HUD,MENU]; clean=[a for a in ed if not call(A+'is_dirty',asset_path=a)]; assert not clean,clean
    return {'saved':call(A+'save_assets',asset_paths=ed)}
