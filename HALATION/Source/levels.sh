set -e
./master
ffmpeg -hide_banner -f f32le -ar 48000 -ac 2 -i build/master.raw -af ebur128=peak=true -f null - 2>build/loud.log
tail -12 build/loud.log
python3 measure.py|grep raw
