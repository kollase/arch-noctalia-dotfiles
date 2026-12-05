# Arch · Noctalia · Umbriel

Моя конфигурация Arch Linux для ноутбука: минималистичный Wayland-десктоп,
полупрозрачный Foot и быстрый Zsh. Снимок рабочего окружения от **5 декабря 2026**.

Если коротко ответить на «что у тебя за сборка»: **обычный Arch Linux + Umbriel + Noctalia**.
Это dotfiles и описание настройки, а не отдельный дистрибутив или установочный ISO.

## Из чего состоит

| Компонент | Что использую |
| --- | --- |
| Система | Arch Linux, systemd, Wayland |
| Композитор | [Umbriel](https://docs.noctalia.dev/umbriel/), scrolling layout |
| Панель, launcher, уведомления, блокировка | [Noctalia 5](https://docs.noctalia.dev/noctalia/) |
| Экран входа | Noctalia Greeter + greetd |
| Файловый менеджер | Luciole |
| Терминал | Foot, JetBrains Mono 11, отступы 16×12 |
| Оформление | Встроенная тёмная палитра Noctalia, непрозрачность Foot 92%, blur radius 3 |
| Shell | Zsh, нативный prompt, autosuggestions, syntax highlighting, completion |
| Приветствие | Компактный Fastfetch с ASCII-логотипом Arch |
| Звук и видео | PipeWire, WirePlumber, libcamera, Umbriel XDG portal |
| Раскладка | US/RU, переключение Alt+Shift |
| Редакторы | Neovim и Code OSS |
| Инфраструктура | kubectl, Helm, k9s, Flux, Kustomize, SOPS, OpenTofu |

Цвета Foot генерирует встроенный шаблон Noctalia: новые окна получают актуальную
палитру. Prompt показывает каталог, Git-ветку и результат предыдущей команды.
Полный `git status` и Kubernetes API при каждом prompt не вызываются.
Oh My Zsh и отдельного prompt-демона нет.

## На чём работает

Lenovo ThinkBook 13x G4 IMH / ThinkBook X IMH: Intel Core Ultra 9 185H,
Intel Arc, 16 ГБ RAM, экран 2880×1920 с масштабом 150%.

На этом ноутбуке вручную проверены микрофон, динамики, шаринг экрана, камера
и вход/разблокировка отпечатком. Особенности IPU6 и настройки экрана вынесены
в [профиль ThinkBook](docs/thinkbook.md).

Наблюдения на этой машине, а не гарантированные показатели для любого ПК:

- Около **1,5 ГиБ RAM** в лёгкой рабочей сессии.
- Около **37 мс** от запуска интерактивного Zsh до prompt, включая Fastfetch
  (медиана пяти запусков в отдельном PTY; запуск самого окна Foot сюда не входит).

## Повторить у себя

Сначала установите Arch и компоненты из [инструкции](docs/install.md).
Затем посмотрите, какие файлы будут скопированы:

```bash
git clone https://github.com/kollase/arch-noctalia-dotfiles.git
cd arch-noctalia-dotfiles
python3 scripts/apply.py
```

Применить с резервной копией:

```bash
python3 scripts/apply.py --apply
```

Только терминал и Zsh, с сохранением текущей темы Noctalia:

```bash
python3 scripts/apply.py --terminal-only --apply
```

Профиль именно этого ThinkBook:

```bash
python3 scripts/apply.py --thinkbook --apply
```

Скрипт копирует пользовательские конфиги. Пакеты, greeter, PAM и системные
службы настраиваются отдельно. Он не запускает `sudo` и не меняет login shell.
Резервная копия и команда отката выводятся перед заменой файлов.

## Основные клавиши

| Клавиша | Действие |
| --- | --- |
| Super / Super+Space | Launcher |
| Super+Enter | Foot |
| Super+B / Super+E | Firefox / Luciole |
| Super+Alt+L | Блокировка |
| Super+Q | Закрыть окно |
| Super+O | Обзор рабочих столов |
| Super+1…9 | Рабочий стол |
| Super+Shift+1…9 | Перенести окно на рабочий стол |
| Super+H/J/K/L или стрелки | Переключить фокус |
| Super+Shift+S / Super+S | Убрать в scratchpad / показать |
| Print / Shift+Print / Ctrl+Print | Скриншот области / экрана / окна |
| Ctrl+R в Zsh | Нечёткий поиск по истории |
| → в Zsh | Принять подсказку из истории |

Полный список — в [конфиге Umbriel](home/.config/umbriel/config.toml).

## Что лежит в репозитории

- `home/` — переносимые конфиги интерфейса и терминала.
- `profiles/thinkbook-13x/` — масштаб экрана и фильтр сырых IPU6-устройств.
- `packages/` — списки desktop / terminal / devtools / Intel laptop.
- `docs/` — установка, особенности ноутбука и проверенные версии.
- `scripts/apply.py` — просмотр изменений, копирование и откат.

SSH-ключи, kubeconfig, Git-идентичность, история shell, браузерные профили,
отпечатки, сетевые настройки и пользовательские runtime-данные сюда не входят.
Версии в [снимке](docs/versions-2026-12-05.txt) описывают исходную машину;
Arch и Umbriel обновляются, поэтому это не lockfile.

Конфиг Umbriel основан на стартовом конфиге проекта. Спасибо авторам
[Noctalia, Umbriel, Luciole и Greeter](https://noctalia.dev/),
[Foot](https://codeberg.org/dnkl/foot), Zsh и Fastfetch.
Лицензия собственных конфигов и скриптов — MIT; атрибуция upstream — в [NOTICE](NOTICE).
