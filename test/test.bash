#!/bin/bash
# SPDX-FileCopyrightText: 2026 Haruto KINJO
# SPDX-License-Identifier: BSD-3-Clause

dir=~
[ "$1" != "" ] && dir="$1"
cd "$dir/ros2_ws" || exit 1
source /opt/ros/jazzy/setup.bash
colcon build --packages-select circle_drawing_trainer || exit 1
source install/setup.bash

log=/tmp/circle_scorer.log
ng=0

# 横の半径[$1]、縦の半径[$2]の楕円を、角度[$3]度まで描いた点の並びを作る
ellipse() {
    python3 -c "
import math
a, b, end = $1, $2, math.radians($3)
p = [(a * math.cos(end * i / 60), b * math.sin(end * i / 60)) for i in range(61)]
print('{points: [' + ', '.join('{x: %.4f, y: %.4f}' % q for q in p) + ']}')"
}

send() {
    timeout 30 ros2 topic pub --once /stroke geometry_msgs/msg/Polygon "$1" > /dev/null
}

# [$1]: テスト名、[$2]: ログに出るはずの文字列、[$3]: 送る点の並び
check() {
    before=$(wc -l < "$log")
    send "$3"
    sleep 2
    if tail -n "+$((before + 1))" "$log" | grep -q "$2"; then
        echo "OK: $1"
    else
        echo "NG: $1"
        ng=1
    fi
}

timeout 180 ros2 run circle_drawing_trainer circle_scorer > "$log" 2>&1 &
node_pid=$!
sleep 5

### 形ごとの採点 ###
check "正円" "99.9点 綺麗な円です" "$(ellipse 100 100 360)"
check "横長の楕円" "横長です" "$(ellipse 200 100 360)"
check "縦長の楕円" "縦長です" "$(ellipse 100 150 360)"
check "閉じていない円" "終点を始点に近づけましょう" "$(ellipse 100 100 300)"
check "2周した円" "1周だけ描いてください" "$(ellipse 100 100 720)"

### 例外的な入力 ###
check "点がない" "点が少なすぎます" "{points: []}"
check "動いていない線" "線が動いていません" "{points: [{x: 1.0}, {x: 1.0}, {x: 1.0}]}"
check "nanだけの線" "点が少なすぎます" "{points: [{x: .nan}, {x: .nan}, {x: .nan}]}"
check "例外的な入力のあとの正円" "99.9点" "$(ellipse 1 1 360)"

### トピックの出力 ###
timeout 30 ros2 topic echo --once /circle_score std_msgs/msg/Float32 > /tmp/circle_score.log &
score_pid=$!
timeout 30 ros2 topic echo --once /circle_advice std_msgs/msg/String > /tmp/circle_advice.log &
advice_pid=$!
sleep 5
send "$(ellipse 100 100 360)"
wait "$score_pid" "$advice_pid"
grep -q "data: 99.9" /tmp/circle_score.log || { echo "NG: /circle_score"; ng=1; }
grep -q "data: " /tmp/circle_advice.log || { echo "NG: /circle_advice"; ng=1; }

kill "$node_pid"
cat "$log"                   # 失敗したときの原因調査用
[ "$ng" = 0 ] && echo "すべてのテストに成功しました"
exit "$ng"
