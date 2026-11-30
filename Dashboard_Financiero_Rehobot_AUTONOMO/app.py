import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Indicadores financieros | Corporación Rehobot", page_icon="📊", layout="wide")

# -------------------------------------------------------------------
# DATOS ESTÁTICOS EXTRAÍDOS DE LAS HOJAS FINANCIERAS DEL ARCHIVO FUENTE.
# La aplicación NO abre, importa ni necesita el archivo Excel.
# -------------------------------------------------------------------
DATA = {
 "Objetivo 1 · Preparación y despacho": {
  "color":"#2878E5", "investment":25000, "annual_cost":1200,
  "items":{"Estanterías":9500,"Carros de transporte":5000,"Instalación y capacitación":4000,"Slotting":3000,"Contenedores y etiquetas":2000,"Tableros Kanban":1500},
  "scenarios":{
   "Conservador":{"gross":7887.60,"cost":1200,"net":6687.60,"van_source":-3268.005827,"tir_source":0.09436081,"bc_source":0.88739784,"pri_source":46.2745,"roi_source":0.3059696,"flows":[-25000,5898.84,6687.60,6687.60,6687.60,6687.60]},
   "Esperado":{"gross":11268,"cost":1200,"net":10068,"van_source":7769.671440,"tir_source":0.272258,"bc_source":1.2677112,"pri_source":31.1404,"roi_source":0.968528,"flows":[-25000,8941.20,10068,10068,10068,10068]},
   "Optimista":{"gross":13521.60,"cost":1200,"net":12321.60,"van_source":15128.122951,"tir_source":0.37924647,"bc_source":1.52125344,"pri_source":25.6644,"roi_source":1.4102336,"flows":[-25000,10969.44,12321.60,12321.60,12321.60,12321.60]}
  }
 },
 "Objetivo 2 · Estandarización": {
  "color":"#0EAD91", "investment":18000, "annual_cost":800,
  "items":{"Elaboración de POE":4000,"Capacitación":3500,"Señalización visual":3000,"Validación de procedimientos":3000,"Materiales 5S":2500,"Formatos y checklists":2000},
  "scenarios":{
   "Conservador":{"gross":5376,"cost":800,"net":4576,"van_source":-3595.494793,"tir_source":0.06513526,"bc_source":0.82615111,"pri_source":50.0224,"roi_source":0.21137778,"flows":[-18000,3500.80,4576,4576,4576,4576]},
   "Esperado":{"gross":7680,"cost":800,"net":6880,"van_source":3727.174900,"tir_source":0.23098812,"bc_source":1.18021587,"pri_source":34.0744,"roi_source":0.82577778,"flows":[-18000,5344,6880,6880,6880,6880]},
   "Optimista":{"gross":9216,"cost":800,"net":8416,"van_source":8608.954696,"tir_source":0.32968127,"bc_source":1.41625904,"pri_source":28.2935,"roi_source":1.23537778,"flows":[-18000,6572.80,8416,8416,8416,8416]}
  }
 },
 "Objetivo 3 · Ergonomía": {
  "color":"#F28C28", "investment":1500, "annual_cost":100,
  "items":{"Soportes ajustables":550,"Apoyo y manipulación":350,"OWAS y formatos":250,"Capacitación ergonómica":200,"Seguimiento y verificación":150},
  "scenarios":{
   "Conservador":{"gross":461.16,"cost":100,"net":361.16,"van_source":-409.638273,"tir_source":0.03432977,"bc_source":0.77679010,"pri_source":54.4362,"roi_source":0.11163467,"flows":[-1500,222.812,361.16,361.16,361.16,361.16]},
   "Esperado":{"gross":658.80,"cost":100,"net":558.80,"van_source":201.323399,"tir_source":0.20182938,"bc_source":1.10970014,"pri_source":36.4561,"roi_source":0.73090667,"flows":[-1500,361.16,558.80,558.80,558.80,558.80]},
   "Optimista":{"gross":790.56,"cost":100,"net":690.56,"van_source":608.631181,"tir_source":0.29982810,"bc_source":1.33164017,"pri_source":30.1871,"roi_source":1.14375467,"flows":[-1500,453.392,690.56,690.56,690.56,690.56]}
  }
 },
 "Objetivo 4 · Inventarios": {
  "color":"#8954D8","investment":204,"before_cost":3464.56,"after_cost":1072.58,
  "cost_reduction":0.6904137899,"annual_recurrent":216,
  "items":{"Etiquetas adhesivas para ubicaciones":18,"Señalización zonas A, B y C":32,"Formatos Kardex y vales":10,"Capacitación del personal":72,"Configuración Kardex y ABC":72},
  "scenarios":{
   "Conservador":{"months":24,"gross":1405.23,"recurrent":216,"net":1189.23,"flows":[-204,1189.23,1189.23,1189.23,1189.23,1189.23]},
   "Esperado":{"months":12,"gross":2391.98,"recurrent":216,"net":2175.98,"flows":[-204,2175.98,2175.98,2175.98,2175.98,2175.98]},
   "Optimista":{"months":6,"gross":4365.48,"recurrent":216,"net":4149.48,"flows":[-204,4149.48,4149.48,4149.48,4149.48,4149.48]}
  }
 }
}
OBJECTIVES=list(DATA.keys())
SCENARIOS=["Conservador","Esperado","Optimista"]

def money(v): return f"S/ {v:,.2f}"
def pct(v): return f"{v*100:,.2f}%"
def irr_bisection(flows):
    def npv(rate):
        return sum(cf/((1+rate)**i) for i,cf in enumerate(flows))
    lo,hi=-0.9999,10.0
    flo,fhi=npv(lo),npv(hi)
    while flo*fhi>0 and hi<1e6:
        hi*=2; fhi=npv(hi)
    if flo*fhi>0: return np.nan
    for _ in range(250):
        mid=(lo+hi)/2; fm=npv(mid)
        if abs(fm)<1e-9: return mid
        if flo*fm<=0: hi=mid
        else: lo=mid; flo=fm
    return (lo+hi)/2

def calc(flows,cok):
    years=np.arange(1,6)
    pv=np.array(flows[1:],dtype=float)/((1+cok)**years)
    van=float(flows[0]+pv.sum())
    tir=irr_bisection(flows)
    inv=abs(flows[0]); cum=np.cumsum(flows)
    pri=np.nan
    for i in range(1,len(cum)):
        if cum[i]>=0 and flows[i]>0:
            pri=((i-1)+abs(cum[i-1])/flows[i])*12
            break
    bc=float(pv.sum()/inv) if inv else np.nan
    roi=float((sum(flows[1:])-inv)/inv) if inv else np.nan
    return {"van":van,"tir":tir,"bc":bc,"pri":pri,"roi":roi,"cum":cum,"pv":pv}

st.markdown("""
<style>
.block-container{padding-top:1.2rem;padding-bottom:2rem}
[data-testid="stSidebar"]{background:#17365B}
[data-testid="stSidebar"] *{color:#f4f7fb}
.hero{background:linear-gradient(115deg,#17365B,#234c78);padding:24px 28px;border-radius:16px;color:white;margin-bottom:18px}
.hero h1{font-size:29px;margin:0 0 7px 0}.hero p{margin:0;color:#d8e6f5}
div[data-testid="stMetric"]{background:white;border:1px solid #dce5f0;padding:12px 15px;border-radius:13px}
</style>
""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📊 CORPORACIÓN REHOBOT")
    st.caption("Indicadores económicos y financieros")
    page=st.radio("NAVEGACIÓN",["01 · Resumen general","02 · Flujo financiero","03 · Objetivo 1","04 · Objetivo 2","05 · Objetivo 3","06 · Objetivo 4","07 · Comparativa general"])
    st.divider()
    scenario=st.selectbox("Escenario",SCENARIOS,index=1)
    cok=st.number_input("COK anual (%)",min_value=0.0,max_value=100.0,value=15.0,step=0.5)/100
    st.caption("COK aplicado al recálculo de VAN de objetivos 1–3.")
    st.divider()
    st.caption("Datos financieros incorporados directamente en el código. No se requiere Excel.")

def hero(title,subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)
def chart_note(title,txt):
    st.info(f"**{title}:** {txt}")
def flow_figure(flows,title,color="#2878E5"):
    years=[f"Año {i}" for i in range(6)]
    cum=np.cumsum(flows)
    fig=go.Figure()
    fig.add_bar(x=years,y=flows,name="Flujo neto",marker_color=color)
    fig.add_scatter(x=years,y=cum,name="Flujo acumulado",mode="lines+markers",line=dict(color="#8954D8",width=3),yaxis="y2")
    fig.update_layout(title=title,template="plotly_white",height=390,margin=dict(l=20,r=20,t=55,b=35),legend=dict(orientation="h",y=-.2),yaxis_title="S/",yaxis2=dict(title="Acumulado (S/)",overlaying="y",side="right"))
    return fig
def metrics_row(items):
    cols=st.columns(len(items))
    for col,(label,value) in zip(cols,items):
        col.metric(label,value)

# Build scenario data for current selection.
current={}
for name,d in DATA.items():
    sc=d["scenarios"][scenario]
    current[name]=sc

if page=="01 · Resumen general":
    hero("Centro de análisis financiero","Indicadores económicos y financieros de los cuatro objetivos · Corporación Rehobot")
    # The full project investment includes Obj. 4's independent S/204 investment.
    total_invest=sum(DATA[n]["investment"] for n in OBJECTIVES)
    # Objectives 1–3 are the comparable financial-evaluation set for VAN/TIR.
    flows_123=np.sum([DATA[n]["scenarios"][scenario]["flows"] for n in OBJECTIVES[:3]],axis=0).tolist()
    gen123=calc(flows_123,cok)
    gross123=sum(DATA[n]["scenarios"][scenario]["gross"] for n in OBJECTIVES[:3])
    recurrent123=sum(DATA[n]["scenarios"][scenario]["cost"] for n in OBJECTIVES[:3])
    obj4=DATA[OBJECTIVES[3]]["scenarios"][scenario]
    metrics_row([("Inversión total cuatro objetivos",money(total_invest)),("Beneficio bruto O1–O3",money(gross123)),("VAN consolidado O1–O3",money(gen123["van"])),("TIR consolidada O1–O3",pct(gen123["tir"]))])
    st.caption(f"Escenario {scenario} · COK {pct(cok)} · Horizonte de evaluación: 5 años. El objetivo 4 mantiene su evaluación económica independiente.")
    st.divider()
    c1,c2=st.columns(2)
    with c1:
        inv=pd.DataFrame([{"Objetivo":n.split(" · ")[0],"Inversión":DATA[n]["investment"]} for n in OBJECTIVES])
        fig=px.pie(inv,names="Objetivo",values="Inversión",hole=.55,title="Participación de inversión por objetivo",color="Objetivo")
        fig.update_layout(template="plotly_white",height=370)
        st.plotly_chart(fig,use_container_width=True)
        chart_note("Distribución de inversión","Muestra cómo se distribuye el desembolso inicial total, incluyendo la inversión independiente del objetivo 4.")
    with c2:
        benefit=pd.DataFrame([{"Objetivo":n.split(" · ")[0],"Beneficio bruto":DATA[n]["scenarios"][scenario].get("gross",0),"Costo recurrente":DATA[n]["scenarios"][scenario].get("cost",DATA[n]["scenarios"][scenario].get("recurrent",0))} for n in OBJECTIVES])
        fig=px.bar(benefit,x="Objetivo",y=["Beneficio bruto","Costo recurrente"],barmode="group",title="Beneficio bruto y costo recurrente",color_discrete_sequence=["#2878E5","#F28C28"])
        fig.update_layout(template="plotly_white",height=370)
        st.plotly_chart(fig,use_container_width=True)
        chart_note("Resultado económico","Compara los beneficios y los costos recurrentes del escenario seleccionado en cada objetivo.")
    c1,c2=st.columns(2)
    with c1:
        st.plotly_chart(flow_figure(flows_123,"Flujo consolidado de objetivos 1–3"),use_container_width=True)
        chart_note("Flujo financiero comparable","La evaluación VAN/TIR consolidada se limita a los objetivos 1, 2 y 3, que comparten la misma estructura de evaluación financiera.")
    with c2:
        tirdata=pd.DataFrame([{"Objetivo":n.split(" · ")[0],"TIR":calc(DATA[n]["scenarios"][scenario]["flows"],cok)["tir"]*100} for n in OBJECTIVES[:3]])
        fig=go.Figure()
        fig.add_bar(x=tirdata["Objetivo"],y=tirdata["TIR"],name="TIR",marker_color="#2878E5")
        fig.add_hline(y=cok*100,line_dash="dash",line_color="#F28C28",annotation_text=f"COK {pct(cok)}")
        fig.update_layout(title="TIR frente al COK · objetivos 1–3",template="plotly_white",height=390,yaxis_title="%")
        st.plotly_chart(fig,use_container_width=True)
        chart_note("Rentabilidad","Una TIR superior al COK indica que el rendimiento interno supera la tasa mínima de referencia.")
    st.subheader("Resumen de indicadores")
    rows=[]
    for n in OBJECTIVES[:3]:
        sc=DATA[n]["scenarios"][scenario]; z=calc(sc["flows"],cok)
        rows.append({"Objetivo":n,"Inversión":DATA[n]["investment"],"Beneficio bruto":sc["gross"],"Costo recurrente":sc["cost"],"VAN":z["van"],"TIR":z["tir"],"B/C":z["bc"],"PRI meses":z["pri"],"ROI":z["roi"]})
    rows.append({"Objetivo":"Objetivo 4 · Inventarios (económico)","Inversión":204,"Beneficio bruto":obj4["gross"],"Costo recurrente":obj4["recurrent"],"VAN":np.nan,"TIR":np.nan,"B/C":np.nan,"PRI meses":np.nan,"ROI":np.nan})
    st.dataframe(pd.DataFrame(rows).style.format({"Inversión":"S/ {:,.2f}","Beneficio bruto":"S/ {:,.2f}","Costo recurrente":"S/ {:,.2f}","VAN":"S/ {:,.2f}","TIR":"{:.2%}","B/C":"{:.2f}","PRI meses":"{:.1f}","ROI":"{:.2%}"}),use_container_width=True,hide_index=True)
    st.subheader("Objetivo 4 · Resumen económico independiente")
    metrics_row([("Costo anual antes",money(DATA[OBJECTIVES[3]]["before_cost"])),("Costo anual después",money(DATA[OBJECTIVES[3]]["after_cost"])),("Reducción de costos",pct(DATA[OBJECTIVES[3]]["cost_reduction"])),("Beneficio neto escenario",money(obj4["net"]))])

elif page=="02 · Flujo financiero":
    hero("Flujo financiero","Proyección anual, flujo acumulado y valor presente de los objetivos")
    # Integrated cash flow: add the four objective cash-flow series, but calculate VAN/TIR only for O1–O3.
    flows_all=np.sum([DATA[n]["scenarios"][scenario]["flows"] for n in OBJECTIVES],axis=0).tolist()
    flows_123=np.sum([DATA[n]["scenarios"][scenario]["flows"] for n in OBJECTIVES[:3]],axis=0).tolist()
    z=calc(flows_123,cok)
    metrics_row([("Inversión total",money(abs(flows_all[0]))),("Flujo acumulado año 5",money(np.cumsum(flows_all)[-1])),("VAN O1–O3",money(z["van"])),("TIR O1–O3",pct(z["tir"]))])
    st.plotly_chart(flow_figure(flows_all,"Flujo integrado de los cuatro objetivos"),use_container_width=True)
    years=[f"Año {i}" for i in range(6)]
    pv=[flows_all[0]]+[flows_all[i]/((1+cok)**i) for i in range(1,6)]
    fdf=pd.DataFrame({"Año":years,"Flujo neto":flows_all,"Flujo acumulado":np.cumsum(flows_all),"Valor presente":pv,"Acumulado descontado":np.cumsum(pv)})
    c1,c2=st.columns(2)
    with c1:
        fig=px.area(fdf,x="Año",y="Acumulado descontado",markers=True,title="Flujo acumulado descontado · cuatro objetivos")
        fig.update_layout(template="plotly_white",height=350)
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        fig=px.bar(fdf,x="Año",y="Valor presente",color="Valor presente",color_continuous_scale="Tealgrn",title="Valor presente de los flujos integrados")
        fig.update_layout(template="plotly_white",height=350,showlegend=False)
        st.plotly_chart(fig,use_container_width=True)
    st.dataframe(fdf.style.format({c:"S/ {:,.2f}" for c in fdf.columns if c!="Año"}),use_container_width=True,hide_index=True)
    chart_note("Nota metodológica","El flujo integrado suma los cuatro objetivos para visualizar el movimiento económico conjunto. VAN y TIR consolidados se calculan solo con los objetivos 1–3; el objetivo 4 mantiene su análisis económico independiente.")

elif page.startswith(("03","04","05","06")):
    idx=int(page[:2])-3
    name=OBJECTIVES[idx]; d=DATA[name]; sc=d["scenarios"][scenario]; color=d["color"]
    hero(name,"Indicadores y análisis económico individual · Escenario "+scenario)
    if idx<3:
        z=calc(sc["flows"],cok)
        metrics_row([("Inversión inicial",money(d["investment"])),("Beneficio bruto anual",money(sc["gross"])),("Costo recurrente anual",money(sc["cost"])),("Flujo neto anual",money(sc["net"]))])
        metrics_row([("VAN",money(z["van"])),("TIR",pct(z["tir"])),("COK",pct(cok)),("B/C",f'{z["bc"]:.2f}')])
        metrics_row([("PRI",f'{z["pri"]:.1f} meses' if np.isfinite(z["pri"]) else "No recupera"),("ROI acumulado",pct(z["roi"])),("Horizonte","5 años")])
    else:
        metrics_row([("Inversión inicial",money(d["investment"])),("Costo anual antes",money(d["before_cost"])),("Costo anual después",money(d["after_cost"])),("Reducción de costos",pct(d["cost_reduction"]))])
        metrics_row([("Beneficio bruto",money(sc["gross"])),("Costo recurrente anual",money(sc["recurrent"])),("Beneficio neto anual",money(sc["net"])),("COK de referencia",pct(cok))])
        st.caption("El objetivo 4 conserva su análisis económico independiente. No se muestran VAN ni TIR como indicadores principales.")
    st.divider()
    c1,c2=st.columns([1.25,1])
    with c1:
        st.plotly_chart(flow_figure(sc["flows"],"Flujo neto y acumulado del objetivo",color),use_container_width=True)
    with c2:
        items=pd.DataFrame([{"Partida":k,"Monto":v} for k,v in d["items"].items()])
        fig=px.treemap(items,path=["Partida"],values="Monto",color="Monto",color_continuous_scale="Blues",title="Composición de inversión")
        fig.update_layout(template="plotly_white",height=390)
        st.plotly_chart(fig,use_container_width=True)
    c1,c2=st.columns(2)
    with c1:
        if idx<3:
            fig=go.Figure(go.Waterfall(x=["Inversión","Flujos netos acumulados"],y=[-d["investment"],sum(sc["flows"][1:])],measure=["relative","total"],connector={"line":{"color":"#94a3b8"}}))
            fig.update_layout(title="Relación entre inversión y flujos",template="plotly_white",height=350)
        else:
            fig=go.Figure(go.Waterfall(x=["Costo antes","Reducción","Costo después"],y=[d["before_cost"],-(d["before_cost"]-d["after_cost"]),-d["after_cost"]],measure=["absolute","relative","total"]))
            fig.update_layout(title="Cascada de reducción de costos",template="plotly_white",height=350)
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        if idx<3:
            tir=calc(sc["flows"],cok)["tir"]*100
            fig=go.Figure(go.Indicator(mode="gauge+number",value=tir,title={"text":"TIR (%) frente al COK"},gauge={"axis":{"range":[0,max(50,tir*1.2)]},"bar":{"color":color},"steps":[{"range":[0,cok*100],"color":"#FEE2E2"},{"range":[cok*100,max(50,tir*1.2)],"color":"#DCFCE7"}]}))
        else:
            fig=go.Figure(go.Indicator(mode="gauge+number",value=d["cost_reduction"]*100,number={"suffix":"%"},title={"text":"Reducción de costos"},gauge={"axis":{"range":[0,100]},"bar":{"color":color},"steps":[{"range":[0,50],"color":"#FEE2E2"},{"range":[50,100],"color":"#DCFCE7"}]}))
        fig.update_layout(template="plotly_white",height=350)
        st.plotly_chart(fig,use_container_width=True)
    st.subheader("Comparación de escenarios")
    scen_rows=[]
    for label,ss in d["scenarios"].items():
        if idx<3:
            zz=calc(ss["flows"],cok)
            scen_rows.append({"Escenario":label,"Beneficio bruto":ss["gross"],"Costo recurrente":ss["cost"],"Flujo neto":ss["net"],"VAN":zz["van"],"TIR":zz["tir"],"B/C":zz["bc"],"PRI meses":zz["pri"],"ROI":zz["roi"]})
        else:
            scen_rows.append({"Escenario":label,"Meses de acumulación":ss["months"],"Beneficio bruto":ss["gross"],"Costo recurrente":ss["recurrent"],"Flujo neto":ss["net"]})
    st.dataframe(pd.DataFrame(scen_rows).style.format({"Beneficio bruto":"S/ {:,.2f}","Costo recurrente":"S/ {:,.2f}","Flujo neto":"S/ {:,.2f}","VAN":"S/ {:,.2f}","TIR":"{:.2%}","B/C":"{:.2f}","PRI meses":"{:.1f}","ROI":"{:.2%}"}),use_container_width=True,hide_index=True)
    if idx<3:
        chart_note("Interpretación financiera",f"Con el escenario {scenario.lower()} y COK de {pct(cok)}, el VAN calculado es {money(z['van'])}; la TIR es {pct(z['tir'])}. La comparación permite verificar si el rendimiento supera la tasa mínima exigida.")
    else:
        chart_note("Interpretación económica",f"En el escenario {scenario.lower()}, el costo anual disminuye de {money(d['before_cost'])} a {money(d['after_cost'])}, equivalente a una reducción de {pct(d['cost_reduction'])}. El beneficio neto anual del escenario es {money(sc['net'])}.")

elif page=="07 · Comparativa general":
    hero("Comparativa general","Comparación económica y financiera de los cuatro objetivos")
    rows=[]
    for i,n in enumerate(OBJECTIVES):
        d=DATA[n]; sc=d["scenarios"][scenario]
        if i<3:
            z=calc(sc["flows"],cok)
            rows.append({"Objetivo":n,"Inversión":d["investment"],"Beneficio bruto":sc["gross"],"Costo recurrente":sc["cost"],"Flujo neto":sc["net"],"VAN":z["van"],"TIR":z["tir"],"B/C":z["bc"],"PRI meses":z["pri"],"ROI":z["roi"]})
        else:
            rows.append({"Objetivo":n,"Inversión":d["investment"],"Beneficio bruto":sc["gross"],"Costo recurrente":sc["recurrent"],"Flujo neto":sc["net"],"VAN":np.nan,"TIR":np.nan,"B/C":np.nan,"PRI meses":np.nan,"ROI":np.nan})
    comp=pd.DataFrame(rows)
    c1,c2=st.columns(2)
    with c1:
        fig=px.scatter(comp,x="Inversión",y="Flujo neto",size="Beneficio bruto",color="Objetivo",hover_name="Objetivo",title="Inversión frente a flujo neto")
        fig.update_layout(template="plotly_white",height=390)
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        fig=px.bar(comp,x="Objetivo",y=["Beneficio bruto","Costo recurrente"],barmode="group",title="Beneficio y costo por objetivo")
        fig.update_layout(template="plotly_white",height=390)
        st.plotly_chart(fig,use_container_width=True)
    st.dataframe(comp.style.format({"Inversión":"S/ {:,.2f}","Beneficio bruto":"S/ {:,.2f}","Costo recurrente":"S/ {:,.2f}","Flujo neto":"S/ {:,.2f}","VAN":"S/ {:,.2f}","TIR":"{:.2%}","B/C":"{:.2f}","PRI meses":"{:.1f}","ROI":"{:.2%}"}),use_container_width=True,hide_index=True)
    chart_note("Criterio de comparación","Los objetivos 1–3 se comparan con VAN, TIR, B/C, PRI y ROI. El objetivo 4 se presenta con sus indicadores económicos propios y no se fuerza a utilizar los mismos indicadores financieros.")

st.divider()
st.caption("Dashboard autónomo: los datos financieros están definidos en app.py. No lee archivos Excel ni necesita una base de datos externa.")
