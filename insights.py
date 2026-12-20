"""Written analytical findings; each uses the exact data behind its chart."""
import calendar
import numpy as np
import pandas as pd

STATE_CODES = set('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split())

def ranked_notes(d, col):
    s = d[col].value_counts()
    top, count = s.index[0], int(s.iloc[0])
    ties = int(s.eq(count).sum())
    name = 'shape' if col == 'shape' else 'state/region code'
    return [f'This chart ranks reported {name} categories by frequency.',
            f'{top} leads with {count:,} reports ({count/len(d):.1%} of this selection).'+(f' {ties} categories share the maximum.' if ties>1 else ''),
            f'{len(s):,} distinct categories are present; the chart shows up to 12.',
            'Shape labels describe witness reports, not confirmed objects.' if col=='shape' else 'Raw counts are not population-adjusted and may reflect reporting access.']

def annual(d):
    s=d.year.value_counts().sort_index(); peak=int(s.idxmax()); count=int(s.max())
    notes=[f'The line shows annual report counts for {int(s.index.min())}–{int(s.index.max())}.',
           f'{peak} has the highest count: {count:,} reports ({count/len(d):.1%} of this selection).'+(' Other years tie for the maximum.' if s.eq(count).sum()>1 else ''),
           f'Reports occur in {len(s)} distinct year(s); intervening years with no matching records are plotted as zero.',
           'Changes in archive counts may reflect coverage and reporting behavior, not changes in physical events.']
    if 2014 in s.index: notes.append('2014 is incomplete: the source archive ends on 8 May 2014. Do not interpret its count as a full-year decline.')
    return notes

def map_notes(d):
    s=d.loc[d.state.isin(STATE_CODES),'state'].value_counts(); n=int(s.sum())
    if s.empty: return ['No standard US state codes match this selection; the map cannot display these records.',f'{len(d):,} records remain available in the other views.']
    return ['The map compares raw counts across standard US state codes and DC.',f'{s.index[0]} is the leading mapped region: {s.iloc[0]:,} reports ({s.iloc[0]/n:.1%} of mapped reports).',f'{n:,} reports across {len(s)} mapped regions; {len(d)-n:,} reports are not mapped.', 'A darker region indicates more recorded reports, not a higher per-person likelihood.']

def heatmap(d):
    p=pd.crosstab(d.month,d.hour).reindex(index=range(1,13),columns=range(24),fill_value=0)
    i,j=np.unravel_index(p.values.argmax(),p.shape); n=int(p.iloc[i,j]); m=p.sum(axis=1); h=p.sum(axis=0)
    return ['The heatmap compares report counts for each recorded month and hour.',f'The busiest cell is {calendar.month_name[i+1]} at {j:02d}:00–{j:02d}:59: {n:,} reports.'+(' Other cells share the maximum.' if (p.values==n).sum()>1 else ''),f'Leading month: {calendar.month_name[int(m.idxmax())]} ({int(m.max()):,}); leading hour: {int(h.idxmax()):02d}:00 ({int(h.max()):,}).',f'{d.hour.between(18,23).mean():.1%} of selected reports occur from 18:00 through 23:59.', 'Recorded hours are not converted to a common time zone; counts are not adjusted for exposure or reporting opportunity.']

def duration(d):
    x=d.log10_duration.dropna(); edges=np.linspace(x.min()-.001,x.max()+.001,31); counts,bins=np.histogram(x,bins=edges); i=int(counts.argmax())
    s=d.duration_seconds; q=s.quantile([.25,.5,.75]); n=int(d.duration_iqr_outlier.sum())
    return ['The histogram groups durations on a base-10 logarithmic scale to make the wide range readable.',f'Median duration: {q.loc[.5]:,.2f} seconds; mean: {s.mean():,.2f} seconds. The middle half spans {q.loc[.25]:,.2f}–{q.loc[.75]:,.2f} seconds.',f'The most frequent displayed interval is approximately {10**bins[i]:,.3g}–{10**bins[i+1]:,.3g} seconds ({counts[i]:,} reports).',f'{n:,} reports ({n/len(d):.1%}) carry the original Stage 1 IQR flag. The flag is a screening rule, not proof of an error. Histogram bin edges change with the selected range.']

def boxplot(d):
    top=d['shape'].value_counts().head(8).index; a=d[d['shape'].isin(top)]; med=a.groupby('shape',observed=True).duration_seconds.median().sort_values(ascending=False)
    return ['The boxes compare the middle 50% of durations for up to eight most frequent reported shapes; the central line is the median.',f'{med.index[0]} has the highest displayed median ({med.iloc[0]:,.2f} seconds, {int(a["shape"].eq(med.index[0]).sum()):,} reports).'+(' Other shapes share this median.' if med.eq(med.iloc[0]).sum()>1 else ''),f'{med.index[-1]} has the lowest displayed median ({med.iloc[-1]:,.2f} seconds).', 'Different sample sizes and extreme durations affect interpretation. These descriptive comparisons do not establish that shape causes duration.']

def scatter(d):
    a=d.dropna(subset=['year','duration_seconds']); r=a[['year','duration_seconds']].corr(method='spearman').iloc[0,1]
    if pd.isna(r): result='Spearman correlation is undefined because there are too few observations or one variable is constant.'
    else:
        strength='very weak' if abs(r)<.1 else 'weak' if abs(r)<.3 else 'moderate' if abs(r)<.6 else 'strong'
        result=f'Spearman rho = {r:.3f} across {len(a):,} reports: a {strength} '+('positive' if r>0 else 'negative' if r<0 else 'zero')+' monotonic association (descriptive convention).'
    return ['The scatter plot compares sighting year and duration using a logarithmic duration axis.',result,f'The chart displays {min(len(a),4500):,} reproducibly sampled records; the correlation uses all {len(a):,} valid filtered records.', 'Correlation is not causation; historical reporting coverage and self-reported durations may affect the pattern.']

def hotspots(a,metric,threshold):
    if a.empty: return [f'No group has at least {threshold:,} reports; lower the minimum group size or widen filters.']
    best=a.iloc[0]; units={'reports':'reports','within_state_pct':'% of filtered state reports','median_seconds':'seconds median duration'}
    value=f'{int(best[metric]):,}' if metric=='reports' else f'{best[metric]:,.2f}'
    return [f'This view ranks state × recorded hour-band groups using the selected metric; {len(a):,} groups meet the {threshold:,}-report minimum.',f'Leading group: {best.state} / {best.time_period}, with {value} {units[metric]}.'+(' Other groups share the maximum.' if a[metric].eq(best[metric]).sum()>1 else ''),f'This group has {int(best.reports):,} reports, {best.within_state_pct:.1f}% of its filtered state total, and a median duration of {best.median_seconds:,.2f} seconds.', 'Within-state shares use all filtered state reports before the group-size cutoff. Counts are not population-adjusted; a large median is not evidence of more activity.']
