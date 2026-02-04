以下の機能をもったPythonスクリプトを作成します。
コード管理にはgit、パッケージ管理にはuvを使います。
ライブラリとしてfonttoolsを使用します。

コマンドライン引数:
  -f FONT_FILE  フォントファイル名(.ttc)
  -i TTF_INDEX  .ttfのインデックス
  -o OUT_FILE   出力ファイル名(デフォルト output.svg)
  -t TEXT       入力文字列
  -k            kerning有効

FONT_FILEのTTF_INDEX番目のttfファイルのグリフを使って、
TEXTを描画してSVGフォーマットでOUT_FILEとして出力する。
-k が指定された場合はkerningを有効にする。

フォントファイル名の例: "/System/Library/Fonts/Avenir Next.ttc"

README.mdも更新してください。
Pythonコードはruffで整形してください。
