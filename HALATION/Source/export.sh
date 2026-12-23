set -eu
enc(){
 ffmpeg -nostdin -y -v error -f f32le -ar 48000 -ac 2 -i build/master.raw -i "$1" -map 0:a -map 1:v -c:v copy -disposition:v attached_pic -metadata:s:v title="Front cover" -metadata:s:v comment="Cover (front)" -metadata title=HALATION -metadata album=HALATION -metadata genre="Intelligent Drum and Bass" -fflags +bitexact "${@:2}"
}
enc build/art.jpg -metadata TBPM=168 -c:a libmp3lame -b:a 320k -id3v2_version 3 release/HALATION.mp3 &
mp3_pid=$!
enc release/HALATION-Cover.png -metadata BPM=168 -c:a flac -compression_level 7 -sample_fmt s32 release/HALATION.flac
wait "$mp3_pid"
