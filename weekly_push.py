import os, json, uuid, urllib.request, urllib.error
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
BASE = date(2026,11,16)
INITIAL = ['惟真','婉瑜','琇淇','立華','御心','佳琪']
EXEMPT = {'佳琪','惟真'}
DETAIL = '''姊妹之家整潔分配每個禮拜（一）會輪流

1、客廳：每週一次掃地與拖地-與-消毒桌面
2、飯廳：每週一次掃地與拖地-與-消毒桌面
3、廚房、儲藏室：每週一次掃地與拖地-與-擦拭爐子和流理台
4、外面廁所：每週一次洗刷地面、馬桶、洗手槽、鏡子-和-當週每天留意垃圾量，負責拿到陽台
5、兩個陽台：每週一次打掃地板
6、垃圾回收廚餘（20:30前拿至門外），注意若大垃圾袋用完請幫忙採購（14升）.'''
def rotation(monday):
    weeks=(monday-BASE).days//7
    if weeks<0: raise ValueError('日期早於基準週')
    names=INITIAL.copy()
    for _ in range(weeks):
        names=names[-1:]+names[:-1]
        if names[3] in EXEMPT:
            j=next(i for i in [4,5,0,1,2] if names[i] not in EXEMPT)
            names[3],names[j]=names[j],names[3]
    return names

def message(monday):
    end=monday+timedelta(days=6)
    return f'{monday:%m/%d}—{end:%m/%d}完成請\n'+'\n'.join(f'{i}. {n}' for i,n in enumerate(rotation(monday),1))+'\n\n'+DETAIL

def main():
    today=datetime.now(ZoneInfo('Asia/Taipei')).date()
    if today < date(2026,11,30): return
    monday=today-timedelta(days=today.weekday())
    if os.getenv('PREVIEW')=='1':
        print(message(monday)); return
    group=os.environ['LINE_GROUP_ID']
    token=os.environ['LINE_CHANNEL_ACCESS_TOKEN']
    key=str(uuid.uuid5(uuid.NAMESPACE_URL, f'weekly-cleaning:{group}:{monday}'))
    body=json.dumps({'to':group,'messages':[{'type':'text','text':message(monday)}]},ensure_ascii=False).encode()
    req=urllib.request.Request('https://api.line.me/v2/bot/message/push',data=body,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','X-Line-Retry-Key':key})
    try:
        with urllib.request.urlopen(req,timeout=30) as r: print('LINE accepted',r.status)
    except urllib.error.HTTPError as e:
        if e.code==409 and e.headers.get('x-line-accepted-request-id'): print('Already accepted')
        else: raise
if __name__=='__main__': main()
