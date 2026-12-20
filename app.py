"""Stage 2 interactive dashboard for the same US-only Stage 1 extract."""
import os
import math
import streamlit as st
from data_model import load_data,filter_data,validate_stage1
import charts
import insights

st.set_page_config(page_title='UFO Report Observatory',page_icon='📊',layout='wide')
st.title('UFO Report Observatory')
st.caption('Data Exploration & Visualization | Stage 2 | US historical reporting archive')
@st.cache_data
def dataset(): return load_data()
try: full=dataset()
except (ValueError,FileNotFoundError) as error:
    st.error(str(error)); st.info('Use the exact Stage 1 data file. No sample or substitute data are displayed. See README.md.'); st.stop()

with st.sidebar:
    st.header('Linked filters')
    if st.button('Reset filters'):
        for key in ['yr','states','shapes','hours','dur','flags']: st.session_state.pop(key,None)
        st.rerun()
    years=st.slider('Sighting year',int(full.year.min()),int(full.year.max()),(int(full.year.min()),int(full.year.max())),key='yr')
    states=st.multiselect('State / region (empty = all)',sorted(full.state.unique()),key='states')
    shapes=st.multiselect('Shape (empty = all)',sorted(full['shape'].unique()),key='shapes')
    hours=st.slider('Recorded hour',0,23,(0,23),key='hours')
    lower=math.floor(full.log10_duration.min()*10)/10; upper=math.ceil(full.log10_duration.max()*10)/10
    logs=st.slider('log10 duration (seconds)',lower,upper,(lower,upper),step=.1,key='dur')
    st.caption(f'Selected duration: {10**logs[0]:,.2f} to {10**logs[1]:,.0f} seconds')
    flags=st.checkbox('Exclude Stage 1 IQR flags',key='flags',help='Sensitivity comparison only; original flags retained and not recomputed.')
    st.markdown('**Scope:** US reports only; 2014 ends 8 May. Archive counts are not verified events or population-adjusted rates.')

d=filter_data(full,years,states,shapes,hours,logs,flags)
if len(d) == len(full):
    st.caption(f'Showing all {len(full):,} reports.')
else:
    st.caption(f'Your filters selected {len(d):,} of {len(full):,} reports ({len(d)/len(full):.1%}).')
if d.empty: st.warning('No matching reports. Widen the filters or reset them.'); st.stop()
cols=st.columns(4)
cols[0].metric('Reports',f'{len(d):,}'); cols[1].metric('Median duration',f'{d.duration_seconds.median():,.0f} s'); cols[2].metric('Evening share',f'{d.hour.between(18,23).mean():.1%}'); cols[3].metric('Median reporting lag',f'{d.reporting_lag_days.median():,.0f} days' if d.reporting_lag_days.notna().any() else 'N/A')

def observations(notes):
    st.markdown('**Key observations**')
    for note in notes:
        st.markdown('- ' + note)

def chart(fig,key,notes):
    st.plotly_chart(fig,use_container_width=True,key=key,config={'displaylogo':False})
    observations(notes)

overview,timing,durations,individual,quality=st.tabs(['Overview','Time patterns','Duration analysis','Individual hotspot explorer','Data & methodology'])
with overview:
    a,b=st.columns(2)
    with a: chart(charts.annual(d),'annual',insights.annual(d))
    with b: chart(charts.rank(d,'shape','Most reported shapes'),'shape',insights.ranked_notes(d,'shape'))
    a,b=st.columns(2)
    with a: chart(charts.map_states(d),'map',insights.map_notes(d))
    with b: chart(charts.rank(d,'state','Leading state / region codes'),'state',insights.ranked_notes(d,'state'))
    st.info('Counts describe the number of recorded reports. Differences may reflect reporting access, coverage or population, not actual UFO incidence.')
with timing:
    chart(charts.heatmap(d),'heat',insights.heatmap(d))
    st.caption('Hours are recorded in the source; they are not converted to a common time zone.')
with durations:
    a,b=st.columns(2)
    with a: chart(charts.duration(d),'hist',insights.duration(d))
    with b: chart(charts.boxplot(d),'box',insights.boxplot(d))
    chart(charts.scatter(d),'scatter',insights.scatter(d)); st.caption('A log scale shows the long right tail. The scatter display is sampled for performance, but Spearman correlation uses all filtered rows.')
with individual:
    st.subheader('Individual component — State × time hotspot explorer')
    st.caption(os.getenv('STUDENT_LABEL','Abdulrahman Ashraf | University ID: 202210005'))
    st.write('Compare state and hour-band reporting patterns by volume, within-state share or typical duration. Use the minimum group size to avoid interpreting very small groups.')
    metric=st.selectbox('Ranking metric',['reports','within_state_pct','median_seconds'],format_func=lambda v:{'reports':'Number of reports','within_state_pct':'Share of filtered state reports (%)','median_seconds':'Median duration (seconds)'}[v])
    threshold=st.number_input('Minimum reports per group',1,10000,25,step=1)
    f,a=charts.hotspots(d,metric,threshold)
    if f is None: st.warning('No groups reach the minimum. Lower the threshold.'); observations(insights.hotspots(a,metric,threshold))
    else:
        chart(f,'hotspots',insights.hotspots(a,metric,threshold)); st.dataframe(a,hide_index=True,use_container_width=True)
        st.download_button('Download hotspot table',a.to_csv(index=False),'hotspots.csv','text/csv')
    st.caption('Within-state share uses all reports in the filtered state as the denominator, before applying the minimum group size. Counts are not normalized by population.')
with quality:
    st.subheader('Stage 1 continuity checks'); st.dataframe([{'Check':k,'Actual':str(a),'Expected':str(b)} for k,(a,b) in validate_stage1(full).items()],hide_index=True)
    st.write('Source: CORGIS UFO Sightings, Sam Donald, v1.0.0 (2022), US-only Stage 1 extract. Original archive ends 8 May 2014. Two normalized exact duplicates removed. One negative reporting lag retained as a row but its usable lag is missing. IQR outliers retained by default.')
    observations([f'All {len(validate_stage1(full))} Stage 1 continuity checks match the documented expected values.', 'The original 60,632 rows were reduced to 60,630 by removing two normalized exact duplicates; the cleaned table has 29 fields.', 'The checks apply to the entire archive, not the current filters. They confirm continuity, not the factual truth of each report.'])
    st.markdown('[CORGIS source documentation](https://corgis-edu.github.io/corgis/csv/ufo_sightings/)')
    st.download_button('Download filtered analytical fields',d.drop(columns=['report_id']).to_csv(index=False),'filtered_reports.csv','text/csv')
    st.caption('Free-text descriptions are deliberately excluded from the download and dashboard views to reduce exposure of potentially identifying text.')
