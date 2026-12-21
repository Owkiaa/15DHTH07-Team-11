"""Tính thống kê từ log của lệnh --test (các dòng 'reward: X steps: Y').

Cách dùng:
    python thong_ke_log.py log_lan1.txt [--max-steps 60] [--max-return 60]
- Số episode, reward trung bình, độ lệch chuẩn mẫu giữa các episode.
- Số episode ngã giữa chừng = số dòng có steps < max-steps.
- Return chuẩn hóa = reward trung bình / max-return (60 cho Heading, 299 cho AMPGetup).
Dòng 'av reward:' (tổng kết cuối của repo) bị bỏ qua vì chỉ nhận dòng bắt đầu bằng 'reward:'.
"""
import argparse
import re
import statistics

MAU = re.compile(r"^\s*reward:\s*([-\d.eE+]+)\s+steps:\s*([-\d.eE+]+)")

ap = argparse.ArgumentParser()
ap.add_argument("tep")
ap.add_argument("--max-steps", type=float, default=60.0)
ap.add_argument("--max-return", type=float, default=60.0)
args = ap.parse_args()

reward, steps = [], []
for dong in open(args.tep, encoding="utf-8", errors="ignore"):
    m = MAU.match(dong)
    if m:
        reward.append(float(m.group(1)))
        steps.append(float(m.group(2)))

n = len(reward)
if n < 2:
    raise SystemExit("Không đủ dòng 'reward:' trong " + args.tep)
tb = statistics.mean(reward)
sd = statistics.stdev(reward)
nga = sum(1 for s in steps if s < args.max_steps)
print("Số episode        :", n)
print("Reward TB ± SD    : %.3f ± %.3f" % (tb, sd))
print("Ngã (steps < %g)  : %d (%.1f%%)" % (args.max_steps, nga, 100.0 * nga / n))
print("Return chuẩn hóa  : %.3f (reward TB / %g)" % (tb / args.max_return, args.max_return))
