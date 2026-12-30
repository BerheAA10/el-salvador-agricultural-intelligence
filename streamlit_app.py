"""Native Streamlit companion to the approved GitHub Pages portfolio."""
from math import ceil
import altair as alt
import pandas as pd
import streamlit as st
from portfolio_data import (
    CULTIVARS, NITROGEN, YEARS, MONTHS, PERIODS, METRICS, WATER_METRICS, METHODS, SYSTEMS,
    CATEGORIES, data, figures, annual_rows, grid_rows, reg_rows, selected_stats,
    crop_rows, filter_figures, figure_path, figure_html, boundary_rows,
)

st.set_page_config(page_title="El Salvador AgriGeoInt", page_icon="🌱", layout="wide")
# The approved matched-month subset can exceed Altair’s default 5,000 rows
# by nine records; keep every supplied observation rather than sampling.
alt.data_transformers.disable_max_rows()
GREEN = "#28765d"
PAGE_URL = "https://berheaa10.github.io/el-salvador-agricultural-intelligence/"
REPO_URL = "https://github.com/BerheAA10/el-salvador-agricultural-intelligence"
PAGES = ["Annual indicators", "Spatial indicators", "DSSAT vs. WaPOR", "Major crops & land cover", "Crop water use", "Figure gallery"]

def number(v, digits=2):
    return "—" if v is None or pd.isna(v) else f"{v:,.{digits}f}"

def cultivar_name(c):
    return f"Cultivar {c[1:]}"

def metric_name(k):
    a,b=METRICS[k]
    return f"{a} ({b})"

def csv_download(df, filename, key):
    st.download_button("Download selection (CSV)", data=df.to_csv(index=False).encode("utf-8"), file_name=filename, mime="text/csv", key=key)

def show_figure(f):
    if f["overlays"] or f.get("headingOverlays"):
        st.html(figure_html(f))
    else:
        st.image(str(figure_path(f)), width="stretch")
    st.caption(f'{f["period"]} · {f["description"]}')

def crop_chart(df, metric, label, unit):
    ch=alt.Chart(df).mark_bar(color=GREEN, cornerRadiusEnd=4).encode(
        x=alt.X(f"{metric}:Q", title=f"{label} ({unit})", scale=alt.Scale(zero=True)),
        y=alt.Y("Crop_name:N", title=None, sort="-x"),
        tooltip=[alt.Tooltip("Crop_name:N",title="Crop"),alt.Tooltip(f"{metric}:Q",title=label,format=",.2f")],
    ).properties(height=280)
    st.altair_chart(ch,width="stretch")

with st.sidebar:
    st.markdown("### AgriGeoInt")
    st.caption("Agricultural Geospatial Intelligence · El Salvador")
    page=st.radio("Explore", PAGES, label_visibility="collapsed")
    st.divider()
    st.markdown(f"[GitHub Pages dashboard ↗]({PAGE_URL})")
    st.markdown(f"[Source portfolio ↗]({REPO_URL})")
    st.markdown(f"[Methodology & limitations ↗]({PAGE_URL}methodology.html)")
    st.caption("Research outputs are modeled or satellite-derived; independent field validation is not established.")

st.title("El Salvador · Water, crops & climate intelligence")
st.caption("Integrated Earth observation, geospatial analytics and rainfed maize crop simulation")
m1,m2,m3,m4=st.columns(4)
m1.metric("Maize grid locations", "247")
m2.metric("Historical period", "1995–2025")
m3.metric("Designed scenarios", "153,140")
m4.metric("Matched product years", "5")

if page == "Annual indicators":
    with st.container(border=True):
        left,right=st.columns([1,1.3],vertical_alignment="center")
        with left:
            st.subheader("Historical seasonal water-deficit risk")
            st.write("Explore crop productivity, yield reliability and water-deficit risk across El Salvador.")
            st.caption("Rainfed maize · 1995–2025 · 150 kg N/ha. Gap estimates are for map display only.")
        with right:
            st.image(str(figure_path(figures()[0])),width="stretch")
    st.subheader("Long-term crop performance")
    c1,c2,c3=st.columns(3)
    metric=c1.selectbox("Indicator", data()["metrics"],format_func=metric_name,key="annual_metric")
    cultivar=c2.selectbox("Cultivar",CULTIVARS,index=1,format_func=cultivar_name,key="annual_cultivar")
    nitrogen=c3.selectbox("Nitrogen treatment",NITROGEN,index=2,format_func=lambda n:f"{n} kg N/ha",key="annual_n")
    first,last=st.slider("Year range",1995,2025,(1995,2025),key="annual_year")
    label,unit=METRICS[metric]
    df=pd.DataFrame(annual_rows(metric,cultivar,nitrogen,first,last))
    valid=df.dropna(subset=["Value"])
    a,b,c=st.columns(3)
    a.metric("Selected time period",f"{last-first+1} years")
    b.metric("Mean of annual indicators",f"{number(valid['Value'].mean())} {unit}")
    last_value=df.loc[df.Year==last,"Value"]
    c.metric(f"{last} value",f"{number(last_value.iloc[0] if len(last_value) else None)} {unit}")
    st.altair_chart(alt.Chart(df).mark_line(color=GREEN,point=True).encode(
        x=alt.X("Year:O",title="Year",axis=alt.Axis(labelAngle=-45)),
        y=alt.Y("Value:Q",title=f"{label} ({unit})",scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("Year:O"),alt.Tooltip("Value:Q",title=label,format=",.3f")]
    ).properties(height=365),width="stretch")
    st.caption("National estimates use fixed 2020 rainfed-area weights; modeled planting failures are included. The displayed multiyear mean is the arithmetic mean of annual indicators.")
    export=df.assign(Cultivar=cultivar,Nitrogen_kg_ha=nitrogen,Indicator=metric,Unit=unit)
    csv_download(export,"annual_selection.csv","annual_dl")
    with st.expander("Underlying annual values"):
        st.dataframe(df,hide_index=True,width="stretch")

elif page == "Spatial indicators":
    st.subheader("Geography of maize performance")
    c1,c2,c3=st.columns(3)
    metric=c1.selectbox("Indicator",data()["gridMetrics"],format_func=metric_name,key="grid_metric")
    cultivar=c2.selectbox("Cultivar",CULTIVARS,index=1,format_func=cultivar_name,key="grid_cultivar")
    nitrogen=c3.selectbox("Nitrogen treatment",NITROGEN,index=2,format_func=lambda n:f"{n} kg N/ha",key="grid_n")
    df=pd.DataFrame(grid_rows(metric,cultivar,nitrogen))
    label,unit=METRICS[metric]
    grid=st.selectbox("Inspect a grid location",["All grid locations",*sorted(df.Grid)],key="select_grid")
    valid=df.dropna(subset=["Value"])
    low=float(valid["Value"].min()) if len(valid) else 0.0
    high=float(valid["Value"].max()) if len(valid) else 1.0
    span=high-low if high>low else 1.0
    spatial_scale=alt.Scale(
        domain=[low,low+span/2,low+span],
        range=["#c62d3d","#2b9355","#163171"],
        interpolate="rgb",nice=False,zero=False,
    )
    points=alt.Chart(valid).mark_square(size=110,stroke="white",strokeWidth=0.4).encode(
        x=alt.X("Longitude:Q",title="Longitude (°)",scale=alt.Scale(domain=[-90.2,-87.5],nice=False)),
        y=alt.Y("Latitude:Q",title="Latitude (°)",scale=alt.Scale(domain=[13.05,14.55],nice=False)),
        color=alt.Color("Value:Q", title=f"{label} ({unit})",scale=spatial_scale),
        tooltip=["Grid:N",alt.Tooltip("Longitude:Q",format=".4f"),alt.Tooltip("Latitude:Q",format=".4f"),alt.Tooltip("Value:Q",title=label,format=",.3f")],
    )
    outline=alt.Chart(pd.DataFrame(boundary_rows())).mark_line(color="#354b60",strokeWidth=1.4).encode(
        x=alt.X("Longitude:Q",title="Longitude (°)",scale=alt.Scale(domain=[-90.2,-87.5],nice=False)),
        y=alt.Y("Latitude:Q",title="Latitude (°)",scale=alt.Scale(domain=[13.05,14.55],nice=False)),
        detail="Ring:N", order="Order:Q",
    )
    points=points+outline
    if grid!="All grid locations":
        selected=df[df.Grid==grid]
        point=alt.Chart(selected).mark_square(size=180,filled=False,stroke="#192d24",strokeWidth=3).encode(x="Longitude:Q",y="Latitude:Q")
        points=points+point
        st.metric(f"{grid} · {label}",f"{number(selected.iloc[0]['Value'])} {unit}")
    else:
        selected=df
    st.altair_chart(points.properties(height=480),width="stretch")
    st.caption(f"{df.Value.notna().sum()} / {len(df)} available grid values. Dark outline: supplied El Salvador national administrative boundary (WGS 84). Red indicates lower selected values, green intermediate values, and dark blue higher values. Native simulation centers are shown, not interpolated pixels or exact clipped cell footprints.")
    csv_download(selected.assign(Cultivar=cultivar,Nitrogen_kg_ha=nitrogen,Indicator=metric,Unit=unit),"grid_selection.csv","grid_dl")
    with st.expander("Underlying grid values"):
        st.dataframe(selected,hide_index=True,width="stretch")

elif page == "DSSAT vs. WaPOR":
    st.subheader("Satellite and crop-model agreement")
    st.caption("Rainfed maize · 150 kg N/ha · 2018, 2020, 2023, 2024 and 2025.")
    a,b,c,d=st.columns(4)
    period=a.selectbox("Period",PERIODS,format_func=lambda p:p.replace("_"," "),key="reg_period")
    variable=b.selectbox("Water-use variable",["ET","T"],format_func=lambda v:"Actual ET (T + E)" if v=="ET" else "Transpiration",key="reg_variable")
    cultivar=c.selectbox("Cultivar",CULTIVARS,index=1,format_func=cultivar_name,key="reg_cultivar")
    year=d.selectbox("Matched year",[None,*YEARS],format_func=lambda y:"All matched years" if y is None else str(y),key="reg_year")
    rows=reg_rows(period,variable,cultivar,year)
    stats=selected_stats(period,variable,cultivar,year)
    a,b,c,d=st.columns(4)
    a.metric("Matched records",number(stats["n"],0))
    b.metric("Coefficient of determination (R²)",number(stats["R2"],3))
    c.metric("RMSE against 1:1",number(stats["RMSE_mm"])+" mm" if stats["RMSE_mm"] is not None else "—")
    d.metric("Bias (DSSAT − WaPOR)",number(stats["Bias_mm"])+" mm" if stats["Bias_mm"] is not None else "—")
    if rows:
        df=pd.DataFrame(rows)
        hi=max(20.0,float(df[["WaPOR","DSSAT"]].max().max()))
        step=20 if hi<200 else 50
        limit=ceil(hi/step)*step
        scale=alt.Scale(domain=[0,limit],nice=False,zero=True)
        base=alt.Chart(df).mark_circle(size=25,opacity=.48).encode(
            x=alt.X("WaPOR:Q",title=f"WaPOR {variable} (mm)",scale=scale),
            y=alt.Y("DSSAT:Q",title=f"DSSAT {variable} (mm)",scale=scale),
            color=alt.Color("Year:N",title="Matched year",scale=alt.Scale(domain=YEARS,range=["#407b9f","#c58a42","#438e73","#9277a7","#a24c62"])),
            tooltip=["Year:N",alt.Tooltip("WaPOR:Q",format=".2f"),alt.Tooltip("DSSAT:Q",format=".2f")],
        )
        guide=alt.Chart(pd.DataFrame({"WaPOR":[0,limit],"DSSAT":[0,limit]})).mark_line(strokeDash=[6,4],color="#8b9790").encode(x="WaPOR:Q",y="DSSAT:Q")
        plot=guide+base
        if stats["slope"] is not None:
            x0,x1=float(df.WaPOR.min()),float(df.WaPOR.max())
            fit=pd.DataFrame({"WaPOR":[x0,x1],"DSSAT":[stats["intercept"]+stats["slope"]*x0,stats["intercept"]+stats["slope"]*x1]})
            plot=plot+alt.Chart(fit).mark_line(color="#24342d",strokeWidth=2,clip=True).encode(x="WaPOR:Q",y="DSSAT:Q")
        st.altair_chart(plot.properties(height=465),width="stretch")
        st.caption("Dashed gray: 1:1 line. Solid dark: cultivar-specific ordinary least-squares fit, where defined.")
    else:
        st.info("No matched records for this specific selection.")
    allstats=[]
    for cv in CULTIVARS:
        s=selected_stats(period,variable,cv,year)
        allstats.append({"Cultivar":cultivar_name(cv),"n":int(s["n"]),"R²":s["R2"],"RMSE (mm)":s["RMSE_mm"],"MAE (mm)":s["MAE_mm"],"Bias (mm)":s["Bias_mm"]})
    st.markdown("#### All four cultivars · selected period and year")
    st.dataframe(pd.DataFrame(allstats).round(3),hide_index=True,width="stretch")
    st.caption("Repeated grid-year-period records; descriptive cross-product agreement, not independent field validation. No cultivar-averaged regression is created. Manuscript-reserved static plots are excluded.")

elif page in ("Major crops & land cover","Crop water use"):
    area_only=page=="Major crops & land cover"
    st.subheader("Major crop distribution" if area_only else "Major-crop water-volume allocation")
    st.caption("MapSPAM · 2020" if area_only else "MapSPAM × WaPOR · 2020")
    if area_only:
        system=st.selectbox("Production system",list(SYSTEMS),format_func=SYSTEMS.get,key="land_system")
        method,metric="Source_area","Area_ha"
    else:
        a,b,c=st.columns(3)
        method=a.selectbox("Allocation method",list(METHODS),format_func=METHODS.get,key="water_method")
        system=b.selectbox("Production system",list(SYSTEMS),format_func=SYSTEMS.get,key="water_system")
        metric=c.selectbox("Indicator",list(WATER_METRICS),index=1,format_func=lambda k:WATER_METRICS[k][0],key="water_metric")
    df=pd.DataFrame(crop_rows(method,system)).sort_values(metric,ascending=False)
    label,unit,digits=WATER_METRICS[metric]
    if area_only: label="Reported source crop area"
    a,b,c=st.columns(3)
    a.metric("Five-crop area sum" if area_only else "Five-crop allocation sum",number(df[metric].sum(min_count=5),digits)+" "+unit)
    b.metric("Largest reported crop area" if area_only else "Five-crop area sum",df.iloc[0].Crop_name if area_only else number(df.Area_ha.sum(min_count=5),0)+" ha")
    c.metric("Study crops shown",f"{len(df)} / 5")
    crop_chart(df,metric,label,unit)
    if area_only:
        st.caption("The national Dynamic World land-cover composition and tree estimates are withheld. Reported crop areas are source values, not unique national land area or independently validated harvested area.")
    else:
        st.caption("Annual landscape water-volume allocation scenarios, not crop-season ET, measured crop-specific use, irrigation requirement, or validated water productivity. Depth, ratio and productivity rankings remain withheld. Capacity-capped allocation is a sensitivity scenario.")
    columns=["Crop_name","Area_ha"] if metric=="Area_ha" else ["Crop_name","Area_ha",metric]
    st.dataframe(df[columns].round(2),hide_index=True,width="stretch")
    csv_download(df.assign(Year=2020)[["Year","Method","System","Crop",*columns[1:]]],"major_crop_selection.csv",page+"_download")

else:
    st.subheader("Results atlas")
    a,b,c=st.columns(3)
    category=a.selectbox("Theme",[None,*CATEGORIES],format_func=lambda k:"All themes" if k is None else CATEGORIES[k],key="gallery_category")
    topics=sorted({f["subtopic"] for f in filter_figures(category)})
    subtopic=b.selectbox("Subtopic",[None,*topics],format_func=lambda t:"All subtopics" if t is None else t,key="gallery_subtopic")
    kind=c.selectbox("Figure type",[None,"map","chart"],format_func=lambda t:"All types" if t is None else ("Maps" if t=="map" else "Charts"),key="gallery_type")
    query=st.text_input("Search figures",placeholder="e.g., transpiration, risk, crop distribution")
    found=filter_figures(category,subtopic,kind,query)
    st.caption(f"{len(found)} matching figures · {len(figures())} in atlas")
    if found:
        choice=st.selectbox("Select a figure to enlarge",[f["file"] for f in found],format_func=lambda f:next(v["title"] for v in found if v["file"]==f),key="gallery_fig")
        f=next(v for v in found if v["file"]==choice)
        st.markdown(f"#### {f['title']}")
        show_figure(f)
    else:
        st.info("No matching figures. Change the theme or search term.")

st.divider()
st.caption("Cultivar key: C1 = Cultivar 1 (GF0001); C2 = Cultivar 2 (GF0101); C3 = Cultivar 3 (GF0201); C4 = Cultivar 4 (IB0065).")
st.caption("El Salvador AgriGeoInt · Python & Streamlit companion portfolio")
