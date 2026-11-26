from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'dataset' / 'processed'
COLORS = {
    'Champions': '#1B7F5C', 'Loyal Customers': '#4FA67A',
    'Potential Loyalists': '#9BCB8F', 'New Customers': '#4A90D9',
    'At Risk': '#F2A541', 'Cannot Lose Them': '#E8743B',
    'Hibernating': '#8E9AAF', 'Lost Customers': '#C0392B'
}
ORDER = list(COLORS)

st.set_page_config(page_title='Customer Segmentation | RFM', page_icon='📊', layout='wide')
st.markdown('''<style>
.block-container{padding-top:1.1rem;padding-bottom:1rem;max-width:1500px}
/* Consistent dark dashboard styling */
[data-testid="stMetric"]{background:#182230;border:1px solid #344256;padding:14px 16px;border-radius:10px}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p{color:#DCE6F2 !important;font-weight:600}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] div{color:#FFFFFF !important}
[data-testid="stMetricDelta"]{color:#9FB4CC !important}
header{background:#0E1117}
.stApp{background-color:#0E1117}
[data-testid="stDataFrame"]{border:1px solid #344256;border-radius:8px}
</style>''', unsafe_allow_html=True)

PLOT_BG = '#0E1117'
PLOT_PAPER = '#0E1117'
PLOT_FONT = '#E8EEF7'
GRID = '#344256'

def polish_chart(fig, height=390):
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor=PLOT_PAPER,
        plot_bgcolor=PLOT_BG,
        font=dict(color=PLOT_FONT, family='Arial', size=12),
        title_font=dict(color='#FFFFFF', size=16),
        height=height,
        margin=dict(l=45, r=25, t=65, b=55),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
        legend=dict(font=dict(color=PLOT_FONT)),
    )
    return fig

@st.cache_data
def load_data():
    tx = pd.read_csv(DATA / 'cleaned_transactions.csv', parse_dates=['InvoiceDate'])
    seg = pd.read_csv(DATA / 'customer_segments.csv')
    rfm = pd.read_csv(DATA / 'customer_rfm.csv', parse_dates=['LastPurchaseDate'])
    summary = pd.read_csv(DATA / 'segment_summary.csv')
    cust = seg.merge(rfm[['CustomerID','LastPurchaseDate','GrossSales','RefundAmount']], on='CustomerID', how='left')
    return tx, cust, summary

tx, customers, summary = load_data()

st.markdown('<div style="background:#1F3A5F;padding:16px 22px;border-radius:10px;color:white"><h2 style="margin:0;color:white">Customer Segmentation Using RFM Analysis</h2><div style="opacity:.88">Retail & E-commerce Analytics · Python pipeline output · Snapshot: 10 Dec 2011</div></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header('Dashboard filters')
    countries = sorted(tx.Country.dropna().unique().tolist())
    selected_countries = st.multiselect('Country', countries, default=countries)
    selected_segments = st.multiselect('Customer segment', ORDER, default=ORDER)
    st.caption('RFM values are a customer snapshot. Monthly revenue responds to transaction dates; customer snapshot metrics do not represent historical monthly customer counts.')

# Apply filters consistently
cust_f = customers[customers.Segment.isin(selected_segments)].copy()
if selected_countries:
    cust_f = cust_f[cust_f.CustomerID.isin(tx[tx.Country.isin(selected_countries)].CustomerID.unique())]
else:
    cust_f = cust_f.iloc[0:0]
ids = set(cust_f.CustomerID)
tx_f = tx[tx.CustomerID.isin(ids) & tx.Country.isin(selected_countries)].copy() if selected_countries else tx.iloc[0:0].copy()

# KPIs
revenue = float(tx_f.LineTotal.sum())
customers_n = int(cust_f.CustomerID.nunique())
transactions_n = int(tx_f.loc[tx_f.TransactionType.eq('PURCHASE'),'InvoiceNo'].nunique())
avg_value = revenue / customers_n if customers_n else 0
k = st.columns(4)
k[0].metric('Total Customers', f'{customers_n:,}')
k[1].metric('Net Revenue', f'{revenue:,.2f}')
k[2].metric('Transactions', f'{transactions_n:,}')
k[3].metric('Average Customer Value', f'{avg_value:,.2f}')

page = st.radio('Dashboard page', ['Executive Overview','Customer Segmentation','RFM Analysis'], horizontal=True, label_visibility='collapsed')

if page == 'Executive Overview':
    st.subheader('Executive Overview')
    a,b = st.columns(2)
    monthly = tx_f.assign(Month=tx_f.InvoiceDate.dt.to_period('M').dt.to_timestamp()).groupby('Month',as_index=False).LineTotal.sum()
    fig = px.line(monthly, x='Month', y='LineTotal', markers=True, title='Monthly Net Revenue Trend')
    fig.update_traces(line_color='#1F3A5F', line_width=3)
    fig.update_layout(yaxis_title='Net revenue',xaxis_title='',plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
    polish_chart(fig)

    a.plotly_chart(fig,use_container_width=True)
    seg_counts = cust_f.groupby('Segment').CustomerID.nunique().reindex(ORDER,fill_value=0).reset_index(name='Customers')
    seg_counts = seg_counts[seg_counts.Customers>0]
    donut = px.pie(seg_counts,names='Segment',values='Customers',hole=.58,color='Segment',color_discrete_map=COLORS,title='Customer Distribution by Segment')
    donut.update_layout(paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT,legend_title='')
    polish_chart(donut)

    b.plotly_chart(donut,use_container_width=True)
    c,d = st.columns(2)
    rev_seg = tx_f.groupby('CustomerID').LineTotal.sum().to_frame('Revenue').join(cust_f.set_index('CustomerID')[['Segment']],how='inner').groupby('Segment').Revenue.sum().reindex(ORDER,fill_value=0).reset_index()
    bar = px.bar(rev_seg,x='Revenue',y='Segment',orientation='h',color='Segment',color_discrete_map=COLORS,title='Net Revenue by Segment')
    bar.update_layout(showlegend=False,yaxis={'categoryorder':'array','categoryarray':ORDER[::-1]},plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
    polish_chart(bar)

    c.plotly_chart(bar,use_container_width=True)
    country = tx_f.groupby('Country',as_index=False).LineTotal.sum().sort_values('LineTotal',ascending=False)
    cb = px.bar(country,x='Country',y='LineTotal',title='Country-wise Net Revenue',text_auto=',.0f')
    cb.update_traces(marker_color='#4A90D9')
    cb.update_layout(plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT,yaxis_title='Net revenue',xaxis_title='')
    polish_chart(cb)

    d.plotly_chart(cb,use_container_width=True)
    st.info('December 2011 is a partial month; source transactions end on 9 December 2011. Revenue is net of refunds.')

elif page == 'Customer Segmentation':
    st.subheader('Customer Segmentation')
    cards = st.columns(4)
    counts = cust_f.groupby('Segment').CustomerID.nunique().to_dict()
    for i,s in enumerate(ORDER):
        with cards[i%4]:
            st.markdown(f'<div style="border-left:5px solid {COLORS[s]};padding:9px 12px;background:#182230;border:1px solid #344256;border-radius:8px;margin-bottom:8px"><div style="font-size:12px;color:#DCE6F2">{s}</div><div style="font-size:24px;font-weight:700;color:#FFFFFF">{counts.get(s,0):,}</div></div>',unsafe_allow_html=True)
    rev_by_cust = tx_f.groupby('CustomerID').LineTotal.sum().rename('Revenue').to_frame().join(cust_f.set_index('CustomerID')[['Segment']],how='inner')
    rev_seg = rev_by_cust.groupby('Segment').Revenue.sum().reindex(ORDER,fill_value=0)
    counts_s = cust_f.groupby('Segment').CustomerID.nunique().reindex(ORDER,fill_value=0)
    table = pd.DataFrame({'Segment':ORDER,'Customers':counts_s.values,'Revenue':rev_seg.values})
    table['Customer Share %'] = table.Customers / max(table.Customers.sum(),1)*100
    table['Revenue Contribution %'] = table.Revenue / max(table.Revenue.sum(),1)*100
    x,y = st.columns(2)
    f1=px.bar(table,x='Segment',y='Customers',color='Segment',color_discrete_map=COLORS,title='Customer Count by Segment',text_auto=True)
    f1.update_layout(showlegend=False,xaxis_tickangle=-25,plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
    polish_chart(f1)

    x.plotly_chart(f1,use_container_width=True)
    f2=px.bar(table,x='Segment',y='Revenue',color='Segment',color_discrete_map=COLORS,title='Net Revenue by Segment',text_auto=',.0f')
    f2.update_layout(showlegend=False,xaxis_tickangle=-25,plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
    polish_chart(f2)

    y.plotly_chart(f2,use_container_width=True)
    x,y=st.columns(2)
    f3=px.bar(table,x='Revenue Contribution %',y='Segment',orientation='h',color='Segment',color_discrete_map=COLORS,title='Revenue Contribution')
    f3.update_layout(showlegend=False,plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
    polish_chart(f3)

    x.plotly_chart(f3,use_container_width=True)
    f4=px.treemap(table,path=['Segment'],values='Customers',color='Segment',color_discrete_map=COLORS,title='Customer Segment Distribution')
    polish_chart(f4)

    y.plotly_chart(f4,use_container_width=True)
    st.dataframe(table.style.format({'Revenue':'{:,.2f}','Customer Share %':'{:.2f}%','Revenue Contribution %':'{:.2f}%'}),use_container_width=True,hide_index=True)

else:
    st.subheader('RFM Analysis')
    # Bucket definitions mirror the project's prepared scoring interpretation.
    c1,c2,c3=st.columns(3)
    rec_bins=[-0.001,30,90,180,270,float('inf')]; rec_labels=['0-30 d','31-90 d','91-180 d','181-270 d','271+ d']
    freq_bins=[0,1,3,6,10,float('inf')]; freq_labels=['1','2-3','4-6','7-10','11+']
    mon_bins=[-float('inf'),500,1000,5000,10000,float('inf')]; mon_labels=['<500','500-1K','1K-5K','5K-10K','10K+']
    plot_cust=cust_f.copy()
    plot_cust['Recency Bucket']=pd.cut(plot_cust['Recency'],bins=rec_bins,labels=rec_labels,include_lowest=True)
    plot_cust['Frequency Bucket']=pd.cut(plot_cust['Frequency'],bins=freq_bins,labels=freq_labels,include_lowest=True)
    plot_cust['Monetary Bucket']=pd.cut(plot_cust['Monetary'],bins=mon_bins,labels=mon_labels,include_lowest=True)
    for col,container,title in [('Recency',c1,'Recency Distribution'),('Frequency',c2,'Frequency Distribution'),('Monetary',c3,'Monetary Distribution')]:
        labels=rec_labels if col=='Recency' else freq_labels if col=='Frequency' else mon_labels
        counts_b=plot_cust[col+' Bucket'].value_counts(sort=False).reindex(labels,fill_value=0).rename_axis('Bucket').reset_index(name='Customers')
        fig=px.bar(counts_b,x='Bucket',y='Customers',title=title,text_auto=True)
        fig.update_traces(marker_color='#4A90D9')
        fig.update_layout(plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT)
        polish_chart(fig)

        container.plotly_chart(fig,use_container_width=True)
    top= cust_f.sort_values('Monetary',ascending=False).head(10)[['CustomerID','Segment','Recency','Frequency','RFM_Score','Monetary']]
    left,right=st.columns([1.15,1])
    left.markdown('#### Top 10 Customers by Monetary Value')
    left.dataframe(top.style.format({'Monetary':'{:,.2f}'}),use_container_width=True,hide_index=True)
    score=cust_f.groupby('Segment')[['R_Score','F_Score','M_Score']].mean().reindex(ORDER).dropna().reset_index()
    score_long=score.melt(id_vars='Segment',var_name='Score Type',value_name='Average Score')
    score_long['Score Type']=score_long['Score Type'].map({'R_Score':'Recency','F_Score':'Frequency','M_Score':'Monetary'})
    fig=px.bar(score_long,x='Segment',y='Average Score',color='Score Type',barmode='group',title='Average RFM Scores by Segment',color_discrete_map={'Recency':'#1F3A5F','Frequency':'#4FA67A','Monetary':'#F2A541'})
    fig.update_layout(xaxis_tickangle=-25,plot_bgcolor=PLOT_BG,paper_bgcolor=PLOT_PAPER,font_color=PLOT_FONT,yaxis_range=[0,5])
    polish_chart(fig)

    right.plotly_chart(fig,use_container_width=True)
    st.caption('RFM metrics are customer-level snapshot values; changing the Country or Segment filters changes the displayed customer cohort.')

st.divider()
st.caption('Academic project prototype · Data source: included processed CSVs · Current sample is synthetic (400 customers), not the real UCI Online Retail dataset.')
