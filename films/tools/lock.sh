# lock.sh N... : chosen thumb 1, done yes
cd /home/claude/bongda
for n in "$@"; do n=$(printf %03d $((10#$n))); k=$(ls out/look | grep ^$n); cp out/look/$k/thumb_1.jpg films/thumbs/$n.jpg; grep -q "^done yes" films/$n.txt || sed -i '/^sources /i done yes' films/$n.txt; done
