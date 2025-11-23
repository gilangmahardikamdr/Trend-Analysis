#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pymannkendall as mk
import pandas as pd
import numpy as np
import pymysql as connection
import paramiko
import pandas as pd
from paramiko import SSHClient
from sshtunnel import SSHTunnelForwarder
from os.path import expanduser
import os
from datetime import datetime, timedelta


# In[4]:


# In[5]:


# In[6]:


df_sooltan.head()
df_sooltan['group_referral'] = df_sooltan['group_referral'].str.lower()
tanggal['base_tanggal'] = pd.to_datetime(tanggal['base_tanggal'])


# In[7]:


summary = df_sooltan.groupby('group_referral').agg({'seller_id':'nunique', 'tanggal_terdaftar':'min', 'referral_code':'nunique'}).reset_index()
summary['tanggal_terdaftar'] = summary['tanggal_terdaftar'].dt.date
list_group_tanggal = summary[summary['seller_id'] > 1][['group_referral', 'tanggal_terdaftar', 'referral_code']].values.tolist()


# In[8]:


list_group_tanggal


# In[12]:


list_group_ref = []
list_ref = []
list_trend = []
list_p_val = []
list_p_slope = []

for i in list_group_tanggal:
    tempt = tanggal[tanggal['base_tanggal'].dt.date >= i[1]]
    temp = df_sooltan[df_sooltan['group_referral']==i[0]]
    tempt['base_tanggal'] = tempt['base_tanggal'].dt.date
    temp['tanggal_terdaftar'] =temp['tanggal_terdaftar'].dt.date
    temp = tempt.merge(temp[['tanggal_terdaftar', 'seller_id', 'group_referral']], how = 'left', left_on='base_tanggal', right_on='tanggal_terdaftar')
    temp = temp.groupby('base_tanggal').agg({'seller_id':'nunique'}).reset_index().sort_values(by=['base_tanggal'])
    if temp.shape[0] > 1:
        list_group_ref.append(i[0])
        list_ref = [].append(i[2])
        list_trend.append(mk.original_test(temp[['seller_id']]).trend)
        list_p_val.append(mk.original_test(temp[['seller_id']]).p)
        list_p_slope.append(mk.original_test(temp[['seller_id']]).slope)


# In[13]:


result_daily_aq = pd.DataFrame(list_group_ref,columns=['group_referral'])
result_daily_aq['group_referral'] = list_group_ref
result_daily_aq['trend'] = list_trend
result_daily_aq['p_val'] = list_p_val
result_daily_aq['slope'] = list_p_slope
result_daily_aq['desc'] = 'User Acquisition'


# In[14]:


result_daily_aq


# In[15]:


result_daily_aq.to_csv('daily_trend_aq_20221230.csv', index=False)


# In[16]:


list_group_ref = []
list_trend = []
list_p_val = []
list_p_slope = []

for i in list_group_tanggal:
    tempt = tanggal[(tanggal['base_tanggal'].dt.date >= i[1])&(tanggal['base_tanggal'].dt.dayofweek < 5)]
    temp = df_sooltan[(df_sooltan['group_referral']==i[0])]
    tempt['base_tanggal'] = tempt['base_tanggal'].dt.date
    temp['tanggal_status_qris'] =temp['tanggal_status_qris'].dt.date
    temp = tempt.merge(temp[['tanggal_status_qris', 'seller_id', 'group_referral']], how = 'left', left_on='base_tanggal', right_on='tanggal_status_qris')
    temp = temp.groupby('base_tanggal').agg({'seller_id':'nunique'}).reset_index().sort_values(by=['base_tanggal'])
    list_group_ref.append(i[0])
    list_trend.append(mk.original_test(temp[['seller_id']]).trend)
    list_p_val.append(mk.original_test(temp[['seller_id']]).p)
    list_p_slope.append(mk.original_test(temp[['seller_id']]).slope)


# In[17]:


result_daily_ver = pd.DataFrame(list_group_ref,columns=['group_referral'])
result_daily_ver['trend'] = list_trend
result_daily_ver['p_val'] = list_p_val
result_daily_ver['slope'] = list_p_slope
result_daily_ver['desc'] = 'Verified User'


# In[18]:


result_daily_ver


# In[19]:


result_daily_ver.to_csv('daily_trend_ver_20221230.csv', index=False)


# In[26]:


list_group_ref = []
list_trend_trx_all = []
list_p_val_trx_all = []
list_p_slope_trx_all = []
list_trend_nom_all = []
list_p_val_nom_all = []
list_p_slope_nom_all = []
list_trend_trx_qris = []
list_p_val_trx_qris = []
list_p_slope_trx_qris = []
list_trend_nom_qris = []
list_p_val_nom_qris = []
list_p_slope_nom_qris = []
list_trend_trx_ppob = []
list_p_val_trx_ppob = []
list_p_slope_trx_ppob = []
list_trend_nom_ppob = []
list_p_val_nom_ppob = []
list_p_slope_nom_ppob = []
# category = ['all', 'qris', 'ppob']

for i in list_group_tanggal:
    tempt = tanggal[tanggal['base_tanggal'].dt.date >= i[1]]
    temp = df_sooltan[(df_sooltan['group_referral']==i[0])&((df_sooltan['nom_qris_static'] >= 1000)|(df_sooltan['nom_qris_dynamic'] >= 1000)|(df_sooltan['product_ppob'] == 1))]
    temp['nom_qris'] = temp['nom_qris_static'] + temp['nom_qris_dynamic']
    temp['trx_qris'] = temp['qris_static'] + temp['qris_dynamic']
    temp['product_ppob'] = temp['product_ppob'].fillna(0)
    temp['nom_product_ppob'] = temp['nom_product_ppob'].fillna(0)
    temp['nom_all'] = temp['nom_qris_static'] + temp['nom_qris_dynamic'] + temp['nom_product_ppob'].fillna(0)
    temp['trx_all'] = temp['qris_static'] + temp['qris_dynamic'] + temp['product_ppob'].fillna(0)
    temp['status_update_pay_date'] = pd.to_datetime(temp['status_update_pay_time']).dt.date
    tempt['base_tanggal'] = tempt['base_tanggal'].dt.date
    temp = tempt.merge(temp[['status_update_pay_date', 'group_referral', 'nom_qris', 'trx_qris', 'nom_all', 'trx_all', 'product_ppob', 'nom_product_ppob']], how = 'left', left_on='base_tanggal', right_on='status_update_pay_date')
    temp = temp.groupby('base_tanggal').agg({'nom_qris':'sum','trx_qris':'sum','nom_all':'sum','trx_all':'sum', 'product_ppob':'sum', 'nom_product_ppob':'sum'}).reset_index().sort_values(by=['base_tanggal'])
    list_group_ref.append(i[0])
    list_trend_nom_qris.append(mk.original_test(temp[['nom_qris']]).trend)
    list_p_val_nom_qris.append(mk.original_test(temp[['nom_qris']]).p)
    list_p_slope_nom_qris.append(mk.original_test(temp[['nom_qris']]).slope)
    list_trend_nom_all.append(mk.original_test(temp[['nom_all']]).trend)
    list_p_val_nom_all.append(mk.original_test(temp[['nom_all']]).p)
    list_p_slope_nom_all.append(mk.original_test(temp[['nom_all']]).slope)
    list_trend_nom_ppob.append(mk.original_test(temp[['nom_product_ppob']]).trend)
    list_p_val_nom_ppob.append(mk.original_test(temp[['nom_product_ppob']]).p)
    list_p_slope_nom_ppob.append(mk.original_test(temp[['nom_product_ppob']]).slope)
    list_trend_trx_qris.append(mk.original_test(temp[['trx_qris']]).trend)
    list_p_val_trx_qris.append(mk.original_test(temp[['trx_qris']]).p)
    list_p_slope_trx_qris.append(mk.original_test(temp[['trx_qris']]).slope)
    list_trend_trx_all.append(mk.original_test(temp[['trx_all']]).trend)
    list_p_val_trx_all.append(mk.original_test(temp[['trx_all']]).p)
    list_p_slope_trx_all.append(mk.original_test(temp[['trx_all']]).slope)
    list_trend_trx_ppob.append(mk.original_test(temp[['product_ppob']]).trend)
    list_p_val_trx_ppob.append(mk.original_test(temp[['product_ppob']]).p)
    list_p_slope_trx_ppob.append(mk.original_test(temp[['product_ppob']]).slope)


# In[28]:


tempt = tanggal[tanggal['base_tanggal'] >= pd.to_datetime('2022-02-24')]
temp = df_sooltan[(df_sooltan['group_referral']=='Kartu Santri')&((df_sooltan['nom_qris_static'] >= 1000)|(df_sooltan['nom_qris_dynamic'] >= 1000)|(df_sooltan['product_ppob'] == 1))]
temp['nom_qris'] = temp['nom_qris_static'] + temp['nom_qris_dynamic']
temp['trx_qris'] = temp['qris_static'] + temp['qris_dynamic']
temp['product_ppob'] = temp['product_ppob'].fillna(0)
temp['nom_product_ppob'] = temp['nom_product_ppob'].fillna(0)
temp['nom_all'] = temp['nom_qris_static'] + temp['nom_qris_dynamic'] + temp['nom_product_ppob'].fillna(0)
temp['trx_all'] = temp['qris_static'] + temp['qris_dynamic'] + temp['product_ppob'].fillna(0)
temp['status_update_pay_date'] = pd.to_datetime(temp['status_update_pay_time']).dt.date
temp = tempt.merge(temp[['status_update_pay_date', 'group_referral', 'nom_qris', 'trx_qris', 'nom_all', 'trx_all', 'product_ppob', 'nom_product_ppob']], how = 'left', left_on='base_tanggal', right_on='status_update_pay_date')
temp = temp.groupby('base_tanggal').agg({'nom_qris':'sum','trx_qris':'sum','nom_all':'sum','trx_all':'sum', 'product_ppob':'sum', 'nom_product_ppob':'sum'}).reset_index().sort_values(by=['base_tanggal'])


# In[29]:


result_daily_trx = pd.DataFrame(list_group_ref,columns=['group_referral'])
result_daily_trx['trend_trx_all'] = list_trend_trx_all
result_daily_trx['p_val_trx_all'] = list_p_val_trx_all
result_daily_trx['slope_trx_all'] = list_p_slope_trx_all
result_daily_trx['trend_nom_all'] = list_trend_nom_all
result_daily_trx['p_val_nom_all'] = list_p_val_nom_all
result_daily_trx['slope_nom_all'] = list_p_slope_nom_all
result_daily_trx['trend_trx_qris'] = list_trend_trx_qris
result_daily_trx['p_val_trx_qris'] = list_p_val_trx_qris
result_daily_trx['slope_trx_qris'] = list_p_slope_trx_qris
result_daily_trx['trend_nom_qris'] = list_trend_nom_qris
result_daily_trx['p_val_nom_qris'] = list_p_val_nom_qris
result_daily_trx['slope_nom_qris'] = list_p_slope_nom_qris
result_daily_trx['trend_trx_ppob'] = list_trend_trx_ppob
result_daily_trx['p_val_trx_ppob'] = list_p_val_trx_ppob
result_daily_trx['slope_trx_ppob'] = list_p_slope_trx_ppob
result_daily_trx['trend_nom_ppob'] = list_trend_nom_ppob
result_daily_trx['p_val_nom_ppob'] = list_p_val_nom_ppob
result_daily_trx['slope_nom_ppob'] = list_p_slope_nom_ppob


# In[30]:


mk.original_test([10,20,40,80,160])


# In[31]:


result_daily_trx


# In[32]:


result_daily_trx.to_csv('daily_trend_trx_20221230.csv', index=False)


# In[33]:


list_group_ref = []
list_group_ref_qris = []
list_group_ref_ppob = []
list_trend_user_all = []
list_p_val_user_all = []
list_p_slope_user_all = []
list_trend_user_qris = []
list_p_val_user_qris = []
list_p_slope_user_qris = []
list_trend_user_ppob = []
list_p_val_user_ppob = []
list_p_slope_user_ppob = []
# category = ['all', 'qris', 'ppob']

for i in list_group_tanggal:
    tempt = tanggal[tanggal['base_tanggal'].dt.date >= i[1]]
    temp = df_sooltan[(df_sooltan['group_referral']==i[0])&((df_sooltan['nom_qris_static'] >= 1000)|(df_sooltan['nom_qris_dynamic'] >= 1000)|(df_sooltan['product_ppob'] == 1))]
    temp['trx_qris'] = temp['qris_static'] + temp['qris_dynamic']
    temp['product_ppob'] = temp['product_ppob'].fillna(0)
    temp['trx_all'] = temp['qris_static'] + temp['qris_dynamic'] + temp['product_ppob'].fillna(0)
    temp['status_update_pay_date'] = pd.to_datetime(temp['status_update_pay_time']).dt.date
    temp_qris = temp[(temp['trx_qris']>0)&(temp['group_referral']==i[0])]
    temp_ppob = temp[(temp['product_ppob']>0)&(temp['group_referral']==i[0])]
    tempt['base_tanggal'] = tempt['base_tanggal'].dt.date
    temp = tempt.merge(temp[['status_update_pay_date', 'group_referral', 'seller_id', 'trx_qris', 'trx_all', 'product_ppob']], how = 'left', left_on='base_tanggal', right_on='status_update_pay_date')
    temp_qris = tempt.merge(temp_qris[['status_update_pay_date', 'group_referral', 'seller_id', 'trx_qris', 'trx_all', 'product_ppob']], how = 'left', left_on='base_tanggal', right_on='status_update_pay_date')
    temp_ppob = tempt.merge(temp_ppob[['status_update_pay_date', 'group_referral', 'seller_id', 'trx_qris', 'trx_all', 'product_ppob']], how = 'left', left_on='base_tanggal', right_on='status_update_pay_date')
    if not temp_qris.empty:
        list_group_ref_qris.append(i[0])
        temp_qris = temp_qris.groupby('base_tanggal').agg({'seller_id':'nunique'}).reset_index().sort_values(by=['base_tanggal'])
        list_trend_user_qris.append(mk.original_test(temp_qris[['seller_id']]).trend)
        list_p_val_user_qris.append(mk.original_test(temp_qris[['seller_id']]).p)
        list_p_slope_user_qris.append(mk.original_test(temp_qris[['seller_id']]).slope)
    if not temp_ppob.empty:
        list_group_ref_ppob.append(i[0])
        temp_ppob = temp_ppob.groupby('base_tanggal').agg({'seller_id':'nunique'}).reset_index().sort_values(by=['base_tanggal'])
        list_trend_user_ppob.append(mk.original_test(temp_ppob[['seller_id']]).trend)
        list_p_val_user_ppob.append(mk.original_test(temp_ppob[['seller_id']]).p)
        list_p_slope_user_ppob.append(mk.original_test(temp_ppob[['seller_id']]).slope)
    temp = temp.groupby('base_tanggal').agg({'seller_id':'nunique'}).reset_index().sort_values(by=['base_tanggal'])
    list_group_ref.append(i[0])
    list_trend_user_all.append(mk.original_test(temp[['seller_id']]).trend)
    list_p_val_user_all.append(mk.original_test(temp[['seller_id']]).p)
    list_p_slope_user_all.append(mk.original_test(temp[['seller_id']]).slope)


# In[34]:


result_daily_user_trx_all = pd.DataFrame(list_group_ref,columns=['group_referral'])
result_daily_user_trx_all['trend'] = list_trend_user_all
result_daily_user_trx_all['p_val'] = list_p_val_user_all
result_daily_user_trx_all['slope'] = list_p_slope_user_all
result_daily_user_trx_all['descr'] = 'User Transaksi PPOB dan QRIS'


# In[35]:


result_daily_user_trx_all


# In[36]:


result_daily_user_trx_qris = pd.DataFrame(list_group_ref_qris,columns=['group_referral'])
result_daily_user_trx_qris['trend'] = list_trend_user_qris
result_daily_user_trx_qris['p_val'] = list_p_val_user_qris
result_daily_user_trx_qris['slope'] = list_p_slope_user_qris
result_daily_user_trx_qris['descr'] = 'User Transaksi QRIS'


# In[37]:


result_daily_user_trx_qris


# In[38]:


result_daily_user_trx_ppob = pd.DataFrame(list_group_ref_ppob,columns=['group_referral'])
result_daily_user_trx_ppob['trend'] = list_trend_user_ppob
result_daily_user_trx_ppob['p_val'] = list_p_val_user_ppob
result_daily_user_trx_ppob['slope'] = list_p_slope_user_ppob
result_daily_user_trx_ppob['descr'] = 'User Transaksi PPOB'


# In[39]:


result_daily_user_trx_ppob


# In[3]:


mk.original_test([1000,1000,1000,1000,1000]).slope


# In[38]:


pd.concat([result_daily_user_trx_all,result_daily_user_trx_qris,result_daily_user_trx_ppob]).to_csv('daily_trend_user_trx.csv', index=False)

