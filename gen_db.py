#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 TG 收到的 CF 官方反代测试 CSV 整理成结构化数据集。

输出：index.json（索引+中文映射）、colo/<CODE>.json|.txt、country/<CC>.txt、all.txt
"""
import csv, json, os, sys, collections, datetime

SRC = "/Users/joey/Downloads/Telegram Desktop"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/Users/joey/bc/cfnew-ipdb"

# colo -> (中文城市, 国家码)
COLO_CN = {
    'ADL': ('阿德莱德', 'AU'), 'AKL': ('奥克兰', 'NZ'), 'AMS': ('阿姆斯特丹', 'NL'),
    'ARN': ('斯德哥尔摩', 'SE'), 'ATH': ('雅典', 'GR'), 'ATL': ('亚特兰大', 'US'),
    'AUS-VET': ('奥斯汀', 'US'), 'BCN': ('巴塞罗那', 'ES'), 'BNE': ('布里斯班', 'AU'),
    'BOD': ('波尔多', 'FR'), 'BOG': ('波哥大', 'CO'), 'BOM': ('孟买', 'IN'),
    'BOS': ('波士顿', 'US'), 'BRU': ('布鲁塞尔', 'BE'), 'CBR': ('堪培拉', 'AU'),
    'CDG': ('巴黎', 'FR'), 'CGK': ('雅加达', 'ID'), 'CHC': ('基督城', 'NZ'),
    'CMH': ('哥伦布', 'US'), 'CPH': ('哥本哈根', 'DK'), 'CPT': ('开普敦', 'ZA'),
    'CWB': ('库里提巴', 'BR'), 'DEL': ('新德里', 'IN'), 'DEN': ('丹佛', 'US'),
    'DFW': ('达拉斯', 'US'), 'DME': ('莫斯科', 'RU'), 'DTW': ('底特律', 'US'),
    'DUB': ('都柏林', 'IE'), 'DUR': ('德班', 'ZA'), 'DUS': ('杜塞尔多夫', 'DE'),
    'EWR': ('纽瓦克', 'US'), 'FCO': ('罗马', 'IT'), 'FOR': ('福塔莱萨', 'BR'),
    'FRA': ('法兰克福', 'DE'), 'FUK': ('福冈', 'JP'), 'GIG': ('里约热内卢', 'BR'),
    'GRU': ('圣保罗', 'BR'), 'HAM': ('汉堡', 'DE'), 'HEL': ('赫尔辛基', 'FI'),
    'HKG': ('香港', 'HK'), 'IAD': ('阿什本', 'US'), 'IAH': ('休斯顿', 'US'),
    'ICN': ('首尔', 'KR'), 'IST': ('伊斯坦布尔', 'TR'), 'JHB': ('新山', 'MY'),
    'JNB': ('约翰内斯堡', 'ZA'), 'KIX': ('大阪', 'JP'), 'KUL': ('吉隆坡', 'MY'),
    'LAX': ('洛杉矶', 'US'), 'LED': ('圣彼得堡', 'RU'), 'LHR': ('伦敦', 'GB'),
    'LIS': ('里斯本', 'PT'), 'LYS': ('里昂', 'FR'), 'MAD': ('马德里', 'ES'),
    'MAN': ('曼彻斯特', 'GB'), 'MCI': ('堪萨斯城', 'US'), 'MEL': ('墨尔本', 'AU'),
    'MIA': ('迈阿密', 'US'), 'MNL': ('马尼拉', 'PH'), 'MRS': ('马赛', 'FR'),
    'MSP': ('明尼阿波利斯', 'US'), 'MUC': ('慕尼黑', 'DE'), 'MXP': ('米兰', 'IT'),
    'NRT': ('东京', 'JP'), 'OKA': ('那霸', 'JP'), 'OMA': ('奥马哈', 'US'),
    'ORD': ('芝加哥', 'US'), 'OSL': ('奥斯陆', 'NO'), 'OTP': ('布加勒斯特', 'RO'),
    'PDX': ('波特兰', 'US'), 'PER': ('珀斯', 'AU'), 'PHX': ('凤凰城', 'US'),
    'POA': ('阿雷格里港', 'BR'), 'PRG': ('布拉格', 'CZ'), 'SEA': ('西雅图', 'US'),
    'SIN': ('新加坡', 'SG'), 'SJC': ('圣何塞', 'US'), 'SOF': ('索非亚', 'BG'),
    'STL': ('圣路易斯', 'US'), 'SYD': ('悉尼', 'AU'), 'TPE': ('台北', 'TW'),
    'TXL': ('柏林', 'DE'), 'VIE': ('维也纳', 'AT'), 'WAW': ('华沙', 'PL'),
    'WLG': ('惠灵顿', 'NZ'), 'YUL': ('蒙特利尔', 'CA'), 'YVR': ('温哥华', 'CA'),
    'YXE': ('萨斯卡通', 'CA'), 'YYC': ('卡尔加里', 'CA'), 'YYZ': ('多伦多', 'CA'),
    'ZRH': ('苏黎世', 'CH'),
}

COUNTRY_CN = {
    'AT': ('奥地利', '🇦🇹', 'EU'), 'AU': ('澳大利亚', '🇦🇺', 'OC'), 'BE': ('比利时', '🇧🇪', 'EU'),
    'BG': ('保加利亚', '🇧🇬', 'EU'), 'BR': ('巴西', '🇧🇷', 'SA'), 'CA': ('加拿大', '🇨🇦', 'NA'),
    'CH': ('瑞士', '🇨🇭', 'EU'), 'CO': ('哥伦比亚', '🇨🇴', 'SA'), 'CZ': ('捷克', '🇨🇿', 'EU'),
    'DE': ('德国', '🇩🇪', 'EU'), 'DK': ('丹麦', '🇩🇰', 'EU'), 'ES': ('西班牙', '🇪🇸', 'EU'),
    'FI': ('芬兰', '🇫🇮', 'EU'), 'FR': ('法国', '🇫🇷', 'EU'), 'GB': ('英国', '🇬🇧', 'EU'),
    'GR': ('希腊', '🇬🇷', 'EU'), 'HK': ('中国香港', '🇭🇰', 'AS'), 'ID': ('印度尼西亚', '🇮🇩', 'AS'),
    'IE': ('爱尔兰', '🇮🇪', 'EU'), 'IN': ('印度', '🇮🇳', 'AS'), 'IT': ('意大利', '🇮🇹', 'EU'),
    'JP': ('日本', '🇯🇵', 'AS'), 'KR': ('韩国', '🇰🇷', 'AS'), 'MY': ('马来西亚', '🇲🇾', 'AS'),
    'NL': ('荷兰', '🇳🇱', 'EU'), 'NO': ('挪威', '🇳🇴', 'EU'), 'NZ': ('新西兰', '🇳🇿', 'OC'),
    'PH': ('菲律宾', '🇵🇭', 'AS'), 'PL': ('波兰', '🇵🇱', 'EU'), 'PT': ('葡萄牙', '🇵🇹', 'EU'),
    'RO': ('罗马尼亚', '🇷🇴', 'EU'), 'RU': ('俄罗斯', '🇷🇺', 'EU'), 'SE': ('瑞典', '🇸🇪', 'EU'),
    'SG': ('新加坡', '🇸🇬', 'AS'), 'TR': ('土耳其', '🇹🇷', 'EU'), 'TW': ('中国台湾', '🇹🇼', 'AS'),
    'US': ('美国', '🇺🇸', 'NA'), 'ZA': ('南非', '🇿🇦', 'AF'),
}

REGION_CN = {
    'AS': '亚太', 'EU': '欧洲', 'NA': '北美', 'SA': '南美', 'OC': '大洋洲', 'AF': '非洲',
}

# 中文别名：让搜索能命中口语说法
ALIAS = {
    'HKG': ['香港', 'hongkong', 'hk', '港'],
    'TPE': ['台北', '台湾', 'taiwan', 'tw'],
    'NRT': ['东京', '成田', 'tokyo', '日本'],
    'KIX': ['大阪', '关西', 'osaka'],
    'FUK': ['福冈', 'fukuoka'],
    'OKA': ['那霸', '冲绳', 'okinawa'],
    'ICN': ['首尔', '仁川', 'seoul', '韩国'],
    'SIN': ['新加坡', '狮城', 'singapore', 'sg'],
    'KUL': ['吉隆坡', '马来', 'malaysia'],
    'JHB': ['新山', '柔佛', 'johor'],
    'LAX': ['洛杉矶', '美西', 'losangeles'],
    'SJC': ['圣何塞', '硅谷', '美西', 'sanjose'],
    'SEA': ['西雅图', '美西', 'seattle'],
    'IAD': ['阿什本', '弗吉尼亚', '美东', 'ashburn'],
    'EWR': ['纽瓦克', '纽约', '美东', 'newyork'],
    'LHR': ['伦敦', 'london', '英国'],
    'FRA': ['法兰克福', 'frankfurt', '德国'],
    'AMS': ['阿姆斯特丹', 'amsterdam', '荷兰'],
    'CDG': ['巴黎', 'paris', '法国'],
    'BOM': ['孟买', 'mumbai', '印度'],
    'CGK': ['雅加达', 'jakarta', '印尼'],
    'SYD': ['悉尼', 'sydney', '澳洲'],
    'MEL': ['墨尔本', 'melbourne', '澳洲'],
    'DME': ['莫斯科', 'moscow', '俄罗斯'],
}


def 读取(路径):
    with open(os.path.join(SRC, 路径), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def 主流程():
    主表 = 读取('cf官方反代测试.csv')
    复测 = 读取('cf官方proxyip测试.csv')
    复测延迟 = {r['ip']: int(r['延迟ms']) for r in 复测}

    分组 = collections.defaultdict(list)
    未知 = collections.Counter()
    for r in 主表:
        colo = r['数据中心']
        if colo not in COLO_CN:
            未知[colo] += 1
            continue
        ip = r['ip']
        分组[colo].append({
            'ip': ip,
            'port': int(r['端口']),
            'lat': int(r['延迟ms']),
            'v': 复测延迟.get(ip),
        })
    if 未知:
        print('未映射 colo（已跳过）:', dict(未知), file=sys.stderr)

    os.makedirs(os.path.join(OUT, 'colo'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'country'), exist_ok=True)

    索引 = []
    国家汇总 = collections.defaultdict(list)
    全量 = []

    for colo in sorted(分组):
        条目 = sorted(分组[colo], key=lambda x: x['lat'])
        城市, cc = COLO_CN[colo]
        国名, 旗, 洲 = COUNTRY_CN[cc]
        延迟表 = [x['lat'] for x in 条目]
        复测数 = sum(1 for x in 条目 if x['v'] is not None)

        with open(os.path.join(OUT, 'colo', colo + '.json'), 'w', encoding='utf-8') as f:
            json.dump({
                'colo': colo, 'city': 城市, 'country': 国名, 'cc': cc,
                'flag': 旗, 'region': REGION_CN[洲], 'count': len(条目),
                'ips': 条目,
            }, f, ensure_ascii=False, separators=(',', ':'))

        行 = [f"{x['ip']}:{x['port']}" for x in 条目]
        with open(os.path.join(OUT, 'colo', colo + '.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(行) + '\n')

        国家汇总[cc].extend(行)
        全量.extend(行)

        关键词 = [colo, colo.lower(), 城市, 国名, cc, cc.lower(), REGION_CN[洲]]
        关键词 += ALIAS.get(colo, [])
        索引.append({
            'colo': colo, 'city': 城市, 'country': 国名, 'cc': cc, 'flag': 旗,
            'region': REGION_CN[洲], 'count': len(条目), 'verified': 复测数,
            'min': 延迟表[0], 'p50': 延迟表[len(延迟表) // 2],
            'kw': sorted(set(k for k in 关键词 if k)),
        })

    for cc, 行 in 国家汇总.items():
        with open(os.path.join(OUT, 'country', cc + '.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(行) + '\n')

    with open(os.path.join(OUT, 'all.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(全量) + '\n')

    索引.sort(key=lambda x: (-x['count'], x['colo']))
    国家索引 = []
    for cc, 行 in sorted(国家汇总.items(), key=lambda kv: -len(kv[1])):
        国名, 旗, 洲 = COUNTRY_CN[cc]
        国家索引.append({
            'cc': cc, 'country': 国名, 'flag': 旗, 'region': REGION_CN[洲],
            'count': len(行),
            'colos': sorted(x['colo'] for x in 索引 if x['cc'] == cc),
        })

    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump({
            'version': datetime.date.today().isoformat(),
            'source': 'cf官方反代测试',
            'total': len(全量),
            'coloCount': len(索引),
            'countryCount': len(国家索引),
            'regions': REGION_CN,
            'colos': 索引,
            'countries': 国家索引,
        }, f, ensure_ascii=False, separators=(',', ':'))

    print(f'colo {len(索引)} 个，国家 {len(国家索引)} 个，IP {len(全量)} 条 -> {OUT}')


if __name__ == '__main__':
    主流程()
