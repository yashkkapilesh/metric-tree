# Record a terminal demo GIF with vhs (https://github.com/charmbracelet/vhs):
#   pip install -e . && vhs docs/demo.tape
Output docs/demo.gif
Set FontSize 16
Set Width 1200
Set Height 760
Set Theme "GitHub Dark"
Set TypingSpeed 40ms

Type "metric-tree --demo | head -34"
Enter
Sleep 4s
Type "metric-tree examples/devtool/product.md --events examples/devtool/events.json --fail-under 80 -q; echo exit=$?"
Enter
Sleep 3s
Type "metric-tree --demo marketplace -f mermaid | head -8"
Enter
Sleep 3s
