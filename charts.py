"""Plotly figures. All callouts are calculated from the current filtered data."""
import calendar
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BLUE='#147D92'; GOLD='#E6A23C'; INK='#17324D'
MONTHS=list(calendar.month_abbr)[1:]

def style(fig,x=None,y=None):
    fig.update_layout(template='plotly_white',font=dict(family='Arial',color=INK,size=13),margin=dict(l=55,r=30,t=75,b=55),height=400,hoverlabel=dict(namelength=-1),title_font_size=18)
    if x: fig.update_xaxes(title=x)
    if y: fig.update_yaxes(title=y)
    return fig

def annual(d):
    s=d.year.value_counts().sort_index(); s=s.reindex(range(int(s.index.min()),int(s.index.max())+1),fill_value=0)
    peak=int(s.idxmax()); n=int(s.max())
    f=go.Figure(go.Scatter(x=s.index,y=s.values,mode='lines+markers',line=dict(color=BLUE,width=2),hovertemplate='%{x}: %{y:,} reports<extra></extra>'))
    f.add_scatter(x=[peak],y=[n],mode='markers',marker=dict(color=GOLD,size=12),showlegend=False,hoverinfo='skip')
    f.add_annotation(x=peak,y=n,text=f'Peak: {peak} | {n:,}',showarrow=True,arrowhead=2,ax=70 if peak < s.index.min() + (s.index.max()-s.index.min())/2 else -70,ay=-32,bgcolor='white')
    f.update_layout(title='Annual sighting reports',showlegend=False)
    if 2014 in s.index: f.add_vline(x=2014,line_dash='dot',line_color='#738699'); f.add_annotation(x=2014,y=0,yref='paper',text='2014 partial',showarrow=False,xanchor='right',yshift=12)
    return style(f,'Sighting year','Reports')

def rank(d,col,title,limit=12):
    s=d[col].value_counts().head(limit).sort_values(); top=s.idxmax(); n=int(s.max())
    f=go.Figure(go.Bar(x=s.values,y=s.index,orientation='h',marker_color=[GOLD if x==top else BLUE for x in s.index],text=s.values,texttemplate='%{text:,}',textposition='outside',cliponaxis=False,hovertemplate='%{y}: %{x:,} reports<extra></extra>'))
    f.update_layout(title=f'{title}<br><sup>Leading category: {top} ({n:,} reports)</sup>'); f.update_xaxes(range=[0,n*1.23]); return style(f,'Reports',col.title())

def duration(d):
    x=d.log10_duration.dropna(); med=d.duration_seconds.median(); edges=np.linspace(x.min()-.001,x.max()+.001,31); counts,bins=np.histogram(x,bins=edges)
    centers=(bins[1:]+bins[:-1])/2; i=int(np.argmax(counts))
    f=go.Figure(go.Bar(x=centers,y=counts,width=np.diff(bins),marker_color=[GOLD if j==i else BLUE for j in range(len(counts))],customdata=np.column_stack([10**bins[:-1],10**bins[1:]]),hovertemplate='%{customdata[0]:.1f}–%{customdata[1]:.1f} seconds<br>%{y:,} reports<extra></extra>'))
    f.add_vline(x=np.log10(med),line_dash='dash',line_color=INK,annotation_text=f'Median: {med:,.1f}s',annotation_position='top right')
    f.add_annotation(x=float(centers[i]),y=int(counts[i]),text=f'Most frequent bin: {int(counts[i]):,}',showarrow=True,arrowhead=2,ax=55,ay=-35,bgcolor='white')
    f.update_layout(title='Duration distribution (log scale)'); return style(f,'log10(duration in seconds)','Reports')

def boxplot(d):
    top=d['shape'].value_counts().head(8).index; a=d[d['shape'].isin(top)]; med=a.groupby('shape',observed=True).duration_seconds.median().sort_values(ascending=False)
    f=px.box(a,x='shape',y='duration_seconds',category_orders={'shape':list(top)},log_y=True,points=False,color_discrete_sequence=[BLUE],title=f'Duration by shape<br><sup>Highest median among top shapes: {med.index[0]} ({med.iloc[0]:,.0f}s)</sup>'); f.add_annotation(x=med.index[0],y=float(np.log10(med.iloc[0])),text=f'Median: {med.iloc[0]:,.1f}s',showarrow=True,arrowhead=2,ax=45,ay=-45,bgcolor='white'); return style(f,'Reported shape','Duration (seconds, log axis)')

def scatter(d):
    a=d.dropna(subset=['year','duration_seconds']); sample=a.sample(min(len(a),4500),random_state=42); r=a[['year','duration_seconds']].corr(method='spearman').iloc[0,1]; label=f'{r:.3f}' if pd.notna(r) else 'undefined (constant or insufficient data)'
    f=px.scatter(sample,x='year',y='duration_seconds',log_y=True,hover_data=['shape','state'],opacity=.45,color_discrete_sequence=[BLUE],title=f'Year versus duration<br><sup>Showing {len(sample):,} of {len(a):,} reports</sup>')
    f.add_annotation(x=0.02,y=0.98,xref='paper',yref='paper',xanchor='left',yanchor='top',
                     text=f'<b>Spearman rho = {label}</b>' if pd.notna(r) else 'Correlation undefined',
                     showarrow=False,bgcolor=INK,font=dict(color='white'),borderpad=5)
    return style(f,'Sighting year','Duration (seconds, log axis)')

def heatmap(d):
    p=pd.crosstab(d.month,d.hour).reindex(index=range(1,13),columns=range(24),fill_value=0); i,j=np.unravel_index(p.values.argmax(),p.shape); n=int(p.iloc[i,j])
    f=go.Figure(go.Heatmap(z=p.values,x=list(range(24)),y=MONTHS,colorscale='Viridis',hovertemplate='%{y}, %{x}:00<br>%{z:,} reports<extra></extra>',colorbar=dict(title='Reports')))
    f.add_annotation(x=j,y=MONTHS[i],text=f'Peak: {n:,}',showarrow=True,ax=60 if j<12 else -60,ay=35 if i<6 else -35,bgcolor='white',font=dict(color=INK))
    f.update_layout(title=f'Reports by month and recorded hour<br><sup>Peak cell: {MONTHS[i]} at {j:02d}:00 ({n:,} reports)</sup>'); f.update_yaxes(autorange='reversed'); return style(f,'Recorded hour','Month')

def map_states(d):
    # Only standard US state codes + DC are valid for the USA-states map.
    valid=set('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split())
    a=d[d.state.isin(valid)].state.value_counts().rename_axis('state').reset_index(name='reports'); omitted=len(d)-int(a.reports.sum())
    if a.empty:
        f=go.Figure(); f.add_annotation(text='No standard state codes in selection',showarrow=False); return style(f)
    peak=a.iloc[0]; f=px.choropleth(a,locations='state',locationmode='USA-states',scope='usa',color='reports',color_continuous_scale='Teal',title=f'US state distribution<br><sup>{int(a.reports.sum()):,} mapped reports · {omitted:,} unmapped</sup>')
    f.add_annotation(x=0.5,y=0,xref='paper',yref='paper',yanchor='top',
                     text=f'<b>{peak.state}</b> leads with {peak.reports:,} reports ({peak.reports/len(d):.1%} of selection)',
                     showarrow=False,bgcolor=INK,font=dict(color='white'),borderpad=5)
    return style(f)

def hotspots(d,metric,min_reports):
    a=d.groupby(['state','time_period'],observed=True).agg(reports=('state','size'),median_seconds=('duration_seconds','median')).reset_index(); a['time_period']=a.time_period.astype(str); a=a[a.reports>=min_reports].copy()
    if a.empty: return None,a
    a['within_state_pct']=100*a.reports/a.state.map(d.state.value_counts()); a=a.sort_values(metric,ascending=False); best=a.iloc[0]; top=a.head(24).copy(); top['group']=top.state+' | '+top.time_period
    labels={'reports':'Reports','within_state_pct':'Within-state share','median_seconds':'Median duration'}
    value={'reports':f'{best.reports:,.0f} reports','within_state_pct':f'{best.within_state_pct:.1f}%',
           'median_seconds':f'{best.median_seconds:,.1f} s'}[metric]
    order=top.group.tolist()[::-1]
    f=px.bar(top,x=metric,y='group',orientation='h',color='time_period',
             hover_data=['reports','median_seconds','within_state_pct'],
             title=f'Hotspot explorer<br><sup>{labels[metric]} by state and recorded hour band</sup>')
    f.update_yaxes(categoryorder='array',categoryarray=order)
    f.update_xaxes(range=[0,max(1,float(best[metric])*1.12)])
    f.add_annotation(x=best[metric],y=order[-1],text=f'<b>{value}</b>',showarrow=True,
                     arrowhead=2,ax=-65,ay=0,bgcolor=INK,font=dict(color='white'),borderpad=4)
    return style(f,labels[metric],'State | hour band').update_layout(height=740,legend_title='Recorded hours'),a
