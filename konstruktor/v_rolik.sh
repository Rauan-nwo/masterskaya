# герой из ателье - в папку ролика: bash konstruktor/v_rolik.sh "C:/Users/.../Имя.geroy.json" P014-imya -> production/P014-imya: герой, сцена-образец и проба out/proba.mp4
node "$(dirname "$0")/v_rolik.mjs" "$1" "$2"
