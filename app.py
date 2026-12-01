import streamlit as st, sqlite3, uuid
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
import altair as alt
DB=Path(__file__).with_name('mobivax.db'); SCHEMA=Path(__file__).with_name('schema.sql')
def con():
 c=sqlite3.connect(DB);c.execute('PRAGMA foreign_keys=ON');return c
def q(sql,p=()):
 with con() as c:return pd.read_sql_query(sql,c,params=p)
with con() as c:c.executescript(SCHEMA.read_text())
def nid():return 'MVX-'+uuid.uuid4().hex[:10].upper()
st.set_page_config('Mobivax Tracker','💉',layout='wide')
st.markdown('''<style>:root{--b:#0033A0;--t:#5CB8B2;--bg:#F5F8FA}.stApp{background:var(--bg)}.block-container{max-width:1500px}[data-testid="stSidebar"]{background:linear-gradient(180deg,#0033A0,#00256F)}[data-testid="stSidebar"] *{color:white!important}.hero{background:linear-gradient(110deg,#0033A0,#5CB8B2);color:white;padding:24px;border-radius:18px;margin-bottom:15px;box-shadow:0 8px 24px #0033A025}.hero h2{color:white;margin:0}.card{background:white;border:1px solid #e4ebf0;border-radius:16px;padding:17px;box-shadow:0 4px 16px #0033A010}.kpi{font-size:1.6rem;font-weight:800;color:#0033A0}.label{color:#607887}.flow{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.node{flex:1;min-width:120px;text-align:center;padding:13px;background:#eef8f7;border-radius:12px;color:#0033A0;font-weight:700}.arrow{color:#5CB8B2;font-size:1.4rem}.stButton>button,.stFormSubmitButton>button{background:linear-gradient(90deg,#0033A0,#5CB8B2)!important;color:white!important;border:0!important;border-radius:10px!important;font-weight:700!important}</style>''',unsafe_allow_html=True)
st.markdown('<div class="hero"><h2>💉 Mobivax Tracker</h2><div>Continuité vaccinale des enfants en mobilité • provenance → transit → destination → suivi</div></div>',unsafe_allow_html=True)
st.warning("PROTOTYPE — données fictives uniquement jusqu'à validation sécurité et protection des données.")
menu=['🏠 Tableau de bord','👶 Enregistrer','🧭 Mobilité','💉 Vaccination','📅 Planification','📋 Suivi','🔄 Transferts','📄 Dossier','⚙️ Comptes','🌍 Pays'];page=st.sidebar.radio('Navigation',menu)
children=q("SELECT child_id,COALESCE(first_name,'')||' '||COALESCE(last_name,'') nom FROM children ORDER BY registration_date DESC"); cm={f"{r.child_id} • {r.nom.strip() or 'Sans nom'}":r.child_id for _,r in children.iterrows()}
def child():
 if not cm:st.info("Enregistrez d'abord un enfant.");return None
 return cm[st.selectbox('Enfant',list(cm))]
if page=='🏠 Tableau de bord':
 today=date.today().isoformat(); total=int(q('SELECT COUNT(*) n FROM children').iloc[0,0]);vacc=int(q('SELECT COUNT(*) n FROM vaccination_events').iloc[0,0]);late=int(q("SELECT COUNT(*) n FROM dose_schedule WHERE due_date<? AND status NOT IN ('ADMINISTREE','ANNULEE')",(today,)).iloc[0,0]);tasks=int(q("SELECT COUNT(*) n FROM follow_up_tasks WHERE status IN ('OUVERTE','EN_COURS')").iloc[0,0]);trans=int(q("SELECT COUNT(DISTINCT child_id) n FROM mobility_events WHERE movement_status='EN_TRANSIT'").iloc[0,0]);refs=int(q("SELECT COUNT(*) n FROM referrals WHERE transfer_status='EN_ATTENTE'").iloc[0,0])
 cols=st.columns(6)
 for c,(i,v,l) in zip(cols,[('👶',total,'Enfants'),('💉',vacc,'Doses'),('⚠️',late,'En retard'),('📋',tasks,'Tâches'),('🚌',trans,'En transit'),('🔄',refs,'Transferts')]):c.markdown(f'<div class="card">{i}<div class="kpi">{v}</div><div class="label">{l}</div></div>',unsafe_allow_html=True)
 st.subheader('Parcours vaccinal en mobilité');st.markdown('<div class="card flow"><div class="node">📍 Provenance</div><div class="arrow">→</div><div class="node">🚌 Transit</div><div class="arrow">→</div><div class="node">💉 Vaccination</div><div class="arrow">→</div><div class="node">🎯 Destination</div><div class="arrow">→</div><div class="node">✅ Suivi</div></div>',unsafe_allow_html=True)
 st.subheader('Carte des points de mobilité')
 m=q("SELECT latitude lat,longitude lon,child_id,stage_type,locality,service_point,arrival_date FROM mobility_events WHERE latitude IS NOT NULL AND longitude IS NOT NULL AND latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180 AND NOT(latitude=0 AND longitude=0) ORDER BY recorded_at DESC")
 if len(m):
  # layer points using requested institutional blue/turquoise
  pts=alt.Chart(m).mark_circle(size=130,opacity=.82,color='#5CB8B2',stroke='#0033A0',strokeWidth=2).encode(longitude='lon:Q',latitude='lat:Q',tooltip=['child_id','stage_type','locality','service_point','arrival_date']).project(type='mercator').properties(height=420)
  st.altair_chart(pts,use_container_width=True)
  st.caption('Points turquoise = étapes de mobilité; contour bleu = identité Mobivax. La version de test n’affiche que les coordonnées saisies.')
 else: st.info('Ajoutez latitude et longitude dans Mobilité pour alimenter la carte. Les valeurs 0,0 sont exclues.')
 a,b=st.columns(2);ds=q('SELECT status,COUNT(*) nombre FROM dose_schedule GROUP BY status')
 with a:
  st.subheader('Statut des doses')
  if len(ds):st.altair_chart(alt.Chart(ds).mark_arc(innerRadius=55).encode(theta='nombre:Q',color=alt.Color('status:N',scale=alt.Scale(range=['#5CB8B2','#F2B84B','#D95757','#0033A0','#71808C'])),tooltip=['status','nombre']).properties(height=290),use_container_width=True)
  else:st.info('Aucune dose planifiée.')
 with b:st.subheader('Priorités');st.markdown(f'<div class="card">🔴 <b>{late}</b> doses en retard<br><br>🟠 <b>{refs}</b> transferts en attente<br><br>📋 <b>{tasks}</b> tâches ouvertes</div>',unsafe_allow_html=True)
elif page=='👶 Enregistrer':
 with st.form('child'):
  a,b,c=st.columns(3);fn=a.text_input('Prénom/code');ln=b.text_input('Nom');sx=c.selectbox('Sexe',['U','F','M','I']);bd=a.date_input('Naissance',value=None);care=b.text_input('Parent/accompagnant');phone=c.text_input('Téléphone');site=a.text_input('Site');cons=b.checkbox('Consentement suivi/contact');ok=st.form_submit_button('➕ Créer le dossier')
 if ok:
  x=nid()
  with con() as db:db.execute('INSERT INTO children(child_id,qr_code,first_name,last_name,sex,birth_date,caregiver_name,caregiver_phone,consent_followup,registration_date,registration_site) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(x,x,fn,ln,sx,bd.isoformat() if bd else None,care,phone,int(cons),date.today().isoformat(),site))
  st.success(x)
elif page=='🧭 Mobilité':
 x=child()
 if x:
  with st.form('mov'):
   typ=st.selectbox('Étape',['PROVENANCE','TRANSIT','DESTINATION_DECLAREE','DESTINATION_CONFIRMEE']);a,b,c=st.columns(3);country=a.text_input('Pays');adm1=b.text_input('Admin 1');adm2=c.text_input('Admin 2');loc=a.text_input('Localité');pt=b.text_input('PoE/point');status=c.selectbox('Statut',['EN_TRANSIT','ARRIVE','DEPART_CONFIRME','INCONNU']);arr=a.date_input('Arrivée',date.today());lat=b.number_input('Latitude',value=0.0,format='%.6f');lon=c.number_input('Longitude',value=0.0,format='%.6f');ok=st.form_submit_button('🧭 Ajouter')
  if ok:
   with con() as db:db.execute('INSERT INTO mobility_events(child_id,stage_type,country,admin1,admin2,locality,service_point,arrival_date,latitude,longitude,movement_status) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(x,typ,country,adm1,adm2,loc,pt,arr.isoformat(),lat,lon,status))
   st.success('Mouvement enregistré et disponible sur la carte.')
elif page=='💉 Vaccination':
 x=child()
 if x:
  with st.form('v'):
   a,b,c=st.columns(3);code=a.text_input('Code vaccin');ant=b.text_input('Antigène');dose=c.text_input('Dose');d=a.date_input("Administration",date.today());proof=b.selectbox('Preuve',['CARNET','REGISTRE','ELECTRONIQUE','DECLARATION','AUTRE']);fac=c.text_input('Structure');lot=a.text_input('Lot');ok=st.form_submit_button('💉 Enregistrer')
  if ok:
   with con() as db:db.execute('INSERT INTO vaccination_events(child_id,vaccine_code,antigen_name,dose_number,administration_date,verification_source,facility,lot_number) VALUES(?,?,?,?,?,?,?,?)',(x,code.upper(),ant,dose,d.isoformat(),proof,fac,lot));db.execute("UPDATE dose_schedule SET status='ADMINISTREE' WHERE child_id=? AND vaccine_code=? AND dose_number=?",(x,code.upper(),dose))
   st.success('Vaccination enregistrée.')
elif page=='📅 Planification':
 x=child()
 if x:
  with st.form('p'):
   a,b,c=st.columns(3);code=a.text_input('Code');ant=b.text_input('Antigène');dose=c.text_input('Dose');due=a.date_input('Date prévue',date.today()+timedelta(days=14));agent=b.text_input('Responsable');rem=c.checkbox('Créer rappel',True);ok=st.form_submit_button('📅 Planifier')
  if ok:
   with con() as db:
    cur=db.execute("INSERT INTO dose_schedule(child_id,vaccine_code,antigen_name,dose_number,due_date,status) VALUES(?,?,?,?,?,'A_VENIR')",(x,code.upper(),ant,dose,due.isoformat()))
    if rem:db.execute("INSERT INTO follow_up_tasks(child_id,schedule_id,task_type,priority,due_date,assigned_to,status,next_action) VALUES(?,?,'RAPPEL','MOYENNE',?,?,'OUVERTE','Contacter')",(x,cur.lastrowid,due.isoformat(),agent))
   st.success('Planifié.')
elif page=='📋 Suivi':st.dataframe(q('SELECT * FROM follow_up_tasks ORDER BY due_date'),use_container_width=True,hide_index=True)
elif page=='🔄 Transferts':
 x=child()
 if x:
  with st.form('r'):
   a,b,c=st.columns(3);o=a.text_input('Origine');d=b.text_input('Destination');z=c.text_input('Zone destination');rd=a.date_input('Date',date.today());ex=b.date_input('Arrivée attendue',date.today()+timedelta(days=3));ok=st.form_submit_button('🔄 Transférer')
  if ok:
   with con() as db:db.execute('INSERT INTO referrals(child_id,origin_site,destination_site,destination_admin1,referral_date,expected_arrival_date) VALUES(?,?,?,?,?,?)',(x,o,d,z,rd.isoformat(),ex.isoformat()));st.success('Transfert créé.')
 st.dataframe(q('SELECT * FROM referrals ORDER BY referral_date DESC'),use_container_width=True,hide_index=True)
elif page=='📄 Dossier':
 x=child()
 if x:
  st.dataframe(q('SELECT * FROM children WHERE child_id=?',(x,)),use_container_width=True,hide_index=True);st.subheader('Vaccinations');st.dataframe(q('SELECT * FROM vaccination_events WHERE child_id=?',(x,)),use_container_width=True,hide_index=True);st.subheader('Mobilité');st.dataframe(q('SELECT stage_type,country,admin1,admin2,locality,service_point,arrival_date,latitude,longitude,movement_status FROM mobility_events WHERE child_id=? ORDER BY arrival_date',(x,)),use_container_width=True,hide_index=True)
elif page=='⚙️ Comptes':
 st.info('Prototype de référentiel. Production : Entra ID/OIDC + MFA + RBAC serveur.')
 with st.form('u'):
  a,b,c=st.columns(3);email=a.text_input('E-mail');name=b.text_input('Nom');role=c.selectbox('Rôle',['SUPER_ADMIN','COUNTRY_ADMIN','VACCINATOR','FOLLOW_UP','ANALYST','READ_ONLY']);country=a.text_input('Code pays');active=b.checkbox('Actif',True);ok=st.form_submit_button('Enregistrer')
 if ok:
  with con() as db:db.execute('INSERT INTO app_users(email,display_name,role,country_code,active) VALUES(?,?,?,?,?) ON CONFLICT(email) DO UPDATE SET display_name=excluded.display_name,role=excluded.role,country_code=excluded.country_code,active=excluded.active',(email,name,role,country or None,int(active)))
 st.dataframe(q('SELECT * FROM app_users'),use_container_width=True,hide_index=True)
elif page=='🌍 Pays':
 with st.form('c'):
  a,b,c=st.columns(3);code=a.text_input('Code ISO');name=b.text_input('Pays');lang=c.selectbox('Langue',['fr','en','ar','pt','es']);tz=a.text_input('Fuseau',value='Africa/Bangui');prefix=b.text_input('Préfixe');a1=c.text_input('Admin 1',value='Préfecture');a2=a.text_input('Admin 2',value='Sous-préfecture');pev=b.text_input('PEV');ok=st.form_submit_button('🌍 Enregistrer')
 if ok:
  with con() as db:db.execute('INSERT INTO countries(country_code,country_name,default_language,timezone,phone_prefix,admin1_label,admin2_label,national_immunization_program) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(country_code) DO UPDATE SET country_name=excluded.country_name',(code.upper(),name,lang,tz,prefix,a1,a2,pev))
 st.dataframe(q('SELECT * FROM countries'),use_container_width=True,hide_index=True)
