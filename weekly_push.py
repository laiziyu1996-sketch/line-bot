
import os
import json
import uuid
import urllib.request
import urllib.error
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

BASE = date(2026, 11, 30)

INITIAL = [
    '御心', '佳琪', '惟真',
    '婉瑜', '琇淇', '立華'
]

TOILET_ORDER = [
    '御心', '婉瑜', '琇淇', '立華'
]

DETAIL = '''姊妹之家整潔分配每個禮拜（一）會輪流

1、客廳：每週一次掃地與拖地-與-消毒桌面
2、飯廳：每週一次掃地與拖地-與-消毒桌面
3、廚房、儲藏室：每週一次掃地與拖地-與-擦拭爐子和流理台
4、外面廁所：每週一次洗刷地面、馬桶、洗手槽、鏡子-和-當週每天留意垃圾量，負責拿到陽台
5、兩個陽台：每週一次打掃地板
6、垃圾回收廚餘（20:30前拿至門外），注意若大垃圾袋用完請幫忙採購（14升）.'''


def rotation(monday):
    weeks = (monday - BASE).days // 7

    if weeks < 0:
        raise ValueError('日期早於基準週')

    toilet = TOILET_ORDER[weeks % 4]

    others = [
        name for name in INITIAL
        if name != toilet
    ]

    shift = (weeks // 4 + weeks % 4) % 5

    others = others[shift:] + others[:shift]

    return [
        others[0],
        others[1],
        others[2],
        toilet,
        others[3],
        others[4]
    ]


def message(monday):
    end = monday + timedelta(days=6)

    return (
        f'{monday:%m/%d}—{end:%m/%d}完成請\n'
        + '\n'.join(
            f'{i}. {name}'
            for i, name in enumerate(
                rotation(monday), 1
            )
        )
        + '\n\n'
        + DETAIL
    )


def main():
    today = datetime.now(
        ZoneInfo('Asia/Taipei')
    ).date()

    if today < BASE:
        return

    monday = today - timedelta(
        days=today.weekday()
    )

    if os.getenv('PREVIEW') == '1':
        print(message(monday))
        return

    group = os.environ['LINE_GROUP_ID']
    token = os.environ['LINE_CHANNEL_ACCESS_TOKEN']

    key = str(uuid.uuid5(
        uuid.NAMESPACE_URL,
        f'weekly-cleaning-v2:{group}:{monday}'
    ))

    body = json.dumps(
        {
            'to': group,
            'messages': [
                {
                    'type': 'text',
                    'text': message(monday)
                }
            ]
        },
        ensure_ascii=False
    ).encode()

    req = urllib.request.Request(
        'https://api.line.me/v2/bot/message/push',
        data=body,
        headers={
            'Authorization': 'Bearer ' + token,
            'Content-Type': 'application/json',
            'X-Line-Retry-Key': key
        }
    )

    try:
        with urllib.request.urlopen(
            req, timeout=30
        ) as r:
            print('LINE accepted', r.status)

    except urllib.error.HTTPError as e:
        if (
            e.code == 409
            and e.headers.get(
                'x-line-accepted-request-id'
            )
        ):
            print('Already accepted')
        else:
            raise


if __name__ == '__main__':
    main()
