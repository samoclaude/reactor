# «Попал!» — откуда что

Пять стволов, нож, три дрона, четыре зомби (`tools/zombies.py`), гранаты, броня, перчатки, окраски, шейдеры, силуэты и анимация сделаны для этой игры кодом (Blender и three.js, скрипты в `tools/`). Чужих моделей и музыки нет.

## Распознавание людей
Всё считается внутри телефона, видео никуда не отправляется.
- MoveNet MultiPose Lightning и MediaPipe Selfie Segmentation — Google, Apache 2.0; файлы моделей из набора `@vladmandic/human-models` (MIT)
- TensorFlow.js 4.22 — Google, Apache 2.0

## Код и шрифты
- three.js 0.188 — MIT (`lib/three-LICENSE.txt`)
- qrcode-generator 2.0.4 (Kazuhiko Arase) — MIT
- jsQR 1.4.0 (Cosmo Wolfe) — Apache 2.0
- Sofia Sans Condensed, Sofia Sans Extra Condensed (Lettersoup) — SIL Open Font License 1.1

## Звуки
Только записи, без музыки и синтеза. Нарезаны и сведены скриптом `tools/sounds.py`.

Стволы и перезарядка, взяты из набора CC-Sounds (https://github.com/Fris0uman/CDDA-Soundpacks), звуки изменены:
- «Беркут» — GoodSoundForYou, CC BY 3.0, https://soundbible.com/2120-9mm-Gunshot.html
- «Барс», «Оса», механика пистолета, автомата, дробовика и затвора — DoctorBoomstick, CC BY 4.0
- «Тулпар» — MATRIXXX_, CC BY, https://freesound.org/people/MATRIXXX_/sounds/473846/
- «Сункар» — battlestar10, CC BY 3.0, https://soundbible.com/1666-M1-Garand-Gunfire.html ; низ — bmlake, CC BY 3.0, https://freesound.org/people/bmlake/sounds/251617/
- гильзы — FST180081, CC BY 4.0, https://freesound.org/people/FST180081/sounds/441806/ и https://freesound.org/people/FST180081/sounds/441809/
- сухой щелчок — Rolly-SFX, CC0, https://freesound.org/people/Rolly-SFX/sounds/528708/
- хаешка и флешка: взрыв — bmlake, CC BY 3.0, https://freesound.org/people/bmlake/sounds/251617/ ; хлопок смока — LeMudCrab, CC0, https://freesound.org/people/LeMudCrab/sounds/163458/
- взрывы дронов — j1987, CC0, https://freesound.org/people/j1987/sounds/140727/ и unfa, CC0, https://freesound.org/people/unfa/sounds/352143/

- нож: клинок и удар — rubberduck, CC0, https://opengameart.org/node/86018 и https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx

Остальное CC0, из наших прошлых игр:
- попадания и взмахи — Kenney (Impact Sounds) и Pixabay; аплодисменты — dianadesim, https://freesound.org/s/130330/
- сердце — patobottos, https://freesound.org/s/369017/ ; кнопка — ShJafari, https://freesound.org/s/747199/ ; отсчёт — Ultra-Edward, https://freesound.org/s/840450/
- старт — LilMati, https://freesound.org/s/523094/ ; отказ — Jacco18, https://freesound.org/s/419023/ ; щит — JoelAudio, https://freesound.org/s/136542/ ; фонарик — Lunardrive, https://freesound.org/s/48979/
- гул дронов: пылесос, ускоренный почти вдвое — brumbar, https://freesound.org/s/146200/ ; зарядка — Burningmonkey, https://freesound.org/s/322021/
- гранаты: треск вспышки — csengeri, https://freesound.org/s/434359/ ; чека — кусачки, https://freesound.org/s/383449/ ; шипение смока — газировка Kenney и дождь по крыше (eRobb4, https://freesound.org/s/344460/); звон в ушах — удар по металлу Kenney, растянутый из кусочков записи
- закупка: ключи — MaGs_007, https://freesound.org/s/349363/ ; куртка — Nox_Sound, https://freesound.org/s/555307/ ; застёжка — Vrymaa, https://freesound.org/s/734641/

Распознавание, второй взгляд: YOLOX-nano, © Megvii Inc., Apache License 2.0, https://github.com/Megvii-BaseDetection/YOLOX . Оставлен только класс «человек», веса переведены в половинную точность (tools/yolo.py).

## Звуки режима «Зомби»
Всё CC0, нарезано и сведено скриптом `tools/sounds_z.py`:
- голоса зомби — artisticdude, https://opengameart.org/content/zombies-sound-pack ; рык Громилы и взмах когтей — ещё и rubberduck, https://opengameart.org/content/80-cc0-creture-sfx-2
- камни, земля, удары — rubberduck, https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx ; гравий — Corsica_S и qubodup, https://opengameart.org/content/42-snow-and-gravel-footsteps
- гул перед роем — гром, срезанный сверху: AyaDrevis, https://freesound.org/s/652690/
