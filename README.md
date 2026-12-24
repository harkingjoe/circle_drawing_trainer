# circle_drawing_trainer

[![test](https://github.com/harkingjoe/circle_drawing_trainer/actions/workflows/test.yml/badge.svg)](https://github.com/harkingjoe/circle_drawing_trainer/actions/workflows/test.yml)

マウスで描いた円を100点満点で採点し、改善点を知らせるROS 2パッケージです。フリーハンドで円を描く練習に使えます。

採点するノードと描画するノードは分かれています。線の座標をトピックに送れば、ほかの入力装置やプログラムで描いた線も採点できます。

## 必要なソフトウェア

- Python 3.12
- Tkinter（`python3-tk`）: `drawing_canvas`で使用
- 日本語フォント（`fonts-noto-cjk`など）: `drawing_canvas`の日本語表示で使用

Ubuntuでは次のコマンドでインストールできます。

```bash
$ sudo apt install python3-tk fonts-noto-cjk
```

## 使い方

ビルドしたワークスペースの設定を読み込んでから、次のコマンドを実行します。

```bash
$ ros2 launch circle_drawing_trainer trainer.launch.py
```

1. 開いた画面の白い部分で、マウスの左ボタンを押したまま円を1周描きます。
2. ボタンを離すと、画面の上に点数とアドバイスが表示されます。
3. もう一度描き始めると、前の線は消えます。

画面を閉じると、すべてのノードが終了します。

### 採点ノードだけを使う

画面のない環境では、採点ノードだけを起動できます。

```bash
$ ros2 run circle_drawing_trainer circle_scorer
```

別の端末から線の座標を送ると、採点ノードの端末に結果が表示されます。次の例では菱形を送っています。

```bash
$ ros2 topic pub --once /stroke geometry_msgs/msg/Polygon "{points: [{x: 1.0, y: 0.0}, {x: 0.0, y: 1.0}, {x: -1.0, y: 0.0}, {x: 0.0, y: -1.0}, {x: 1.0, y: 0.0}]}"
```

採点ノードの出力例（時刻は省略）:

```
[INFO] [circle_scorer]: 77.9点 半径が一定になるように描きましょう。
```

## ノード

### circle_scorer

受け取った線を円として採点し、点数とアドバイスを送ります。

| 種類 | トピック | 型 | 内容 |
|---|---|---|---|
| サブスクライブ | `/stroke` | `geometry_msgs/msg/Polygon` | 描いた順に並べた線の座標（`z`は使わない） |
| パブリッシュ | `/circle_score` | `std_msgs/msg/Float32` | 点数（0から100） |
| パブリッシュ | `/circle_advice` | `std_msgs/msg/String` | アドバイス |

### drawing_canvas

描画用の画面を開き、描いた線を送ります。受け取った点数とアドバイスを画面に表示します。

| 種類 | トピック | 型 | 内容 |
|---|---|---|---|
| パブリッシュ | `/stroke` | `geometry_msgs/msg/Polygon` | マウスで描いた線の座標（単位はピクセル） |
| サブスクライブ | `/circle_score` | `std_msgs/msg/Float32` | 点数 |
| サブスクライブ | `/circle_advice` | `std_msgs/msg/String` | アドバイス |

## 採点方法

100点から次の2つを引きます。0点を下回る場合は0点です。円の大きさは点数に影響しません。

- 半径のばらつき: 半径の標準偏差を平均で割った値の200倍
- 始点と終点のずれ: 2点の距離を平均の半径で割った値の20倍

次の線は0点になります。

- 有効な点が3個未満の線（座標が`nan`や`inf`の点は除いて数える）
- すべての点が同じ位置にある線
- 長さが円周の1.5倍を超える線

## テスト環境

- Ubuntu 24.04 LTS
- ROS 2 Jazzy Jalisco

GitHub Actionsでは、同じ環境で`circle_scorer`の採点と通信をテストしています。`drawing_canvas`の画面は自動テストの対象外です。

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可されます。
- このパッケージのテストとlaunchファイルのコードの一部は、下記のスライド（CC BY-SA 4.0 by Taro Suzuki）のものを、本人の許可を得て自身の著作としたものです。
  - https://github.com/tarolab-cit/lectures/tree/main/robosys2026
- © 2026 Haruto KINJO
