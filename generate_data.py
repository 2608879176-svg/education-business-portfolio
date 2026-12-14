"""生成虚构的在线教育经营数据。仅使用 Python 标准库。"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

rng = random.Random(20261214)
out = Path(__file__).parent / 'data'
out.mkdir(exist_ok=True)
channels = [('搜索', .20, .36), ('短视频', .13, .29), ('转介绍', .28, .44)]
packages = [('基础课', 1999, 700), ('进阶课', 2999, 1100)]
leads = []
payments = []
lessons = []
enrollments = []
for n in range(1, 12001):
    lead_id = f'L{n:06d}'
    channel, conversion, renewal_prob = rng.choices(channels, weights=[4, 4, 2])[0]
    created = date(2026, 1, 1) + timedelta(days=rng.randrange(169))
    leads.append([lead_id, created.isoformat(), channel])
    if rng.random() >= conversion:
        continue
    product, price, service_cost = rng.choice(packages)
    initial_date = created + timedelta(days=rng.randrange(1, 8))
    enrollment_id = 'E' + lead_id[1:]
    due_date = initial_date + timedelta(days=90)
    enrollments.append([enrollment_id, lead_id, product, initial_date.isoformat(), due_date.isoformat(), 24])
    payments.append([f'P{len(payments)+1:06d}', enrollment_id, '新签', initial_date.isoformat(), price, service_cost])
    # 截至 2026-09-30，所有初始课包均已到期；课次只代表初始课包。
    completed = min(24, max(0, round(rng.gauss(16 if channel != '短视频' else 13, 4))))
    for seq in range(1, completed + 1):
        lesson_date = initial_date + timedelta(days=seq * 3)
        lessons.append([enrollment_id, seq, lesson_date.isoformat()])
    if rng.random() < renewal_prob:
        renewal_date = due_date + timedelta(days=rng.randrange(0, 8))
        payments.append([f'P{len(payments)+1:06d}', enrollment_id, '续费', renewal_date.isoformat(), price, service_cost])

costs = []
for month in range(1, 7):
    for channel, base in [('搜索', 90000), ('短视频', 85000), ('转介绍', 30000)]:
        costs.append([f'2026-{month:02d}-01', channel, base + rng.randrange(-8000, 8001, 1000)])

def write(name, headers, rows):
    with (out / name).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

write('leads.csv', ['lead_id', 'created_at', 'channel'], leads)
write('enrollments.csv', ['enrollment_id', 'lead_id', 'product', 'paid_at', 'due_at', 'purchased_lessons'], enrollments)
write('payments.csv', ['payment_id', 'enrollment_id', 'payment_type', 'paid_at', 'amount', 'service_cost'], payments)
write('lessons.csv', ['enrollment_id', 'lesson_no', 'lesson_date'], lessons)
write('channel_costs.csv', ['month_start', 'channel', 'marketing_cost'], costs)
print('线索', len(leads), '课包', len(enrollments), '支付', len(payments), '课次', len(lessons), '渠道成本', len(costs))
