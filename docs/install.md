# Установка и перенос

Этот репозиторий предполагает уже установленный Arch Linux с работающим входом
в систему. Он не размечает диск, не ставит загрузчик и не устанавливает Arch.
Проверенные версии записаны в [снимке](versions-2026-12-05.txt).

## 1. Пакеты

На Arch сначала выполните обычное полное обновление системы:

```bash
sudo pacman -Syu
xargs -a packages/desktop.txt -r sudo pacman -S --needed
xargs -a packages/terminal.txt -r sudo pacman -S --needed
```

В снимке Umbriel и его портал установлены из AUR. Если уже используете `yay`:

```bash
xargs -a packages/aur.txt -r yay -S --needed
```

Просмотрите PKGBUILD перед сборкой. Инструкции upstream:
[Umbriel](https://docs.noctalia.dev/umbriel/installation/),
[Noctalia](https://docs.noctalia.dev/noctalia/getting-started/installation/),
[XDG portal](https://github.com/noctalia-dev/xdg-desktop-portal-umbriel).
Названия пакетов и совместимость могут измениться после даты снимка.

Для варианта «только терминал» достаточно `packages/terminal.txt` и уже
установленной Noctalia. Без Noctalia Foot использует приложенный снимок палитры.

Дополнительный набор инструментов для разработки и инфраструктуры:

```bash
xargs -a packages/devtools.txt -r sudo pacman -S --needed
```

Это клиенты Kubernetes, а не локальный кластер. Kubeconfig, доступы, Git name/email
и авторизацию GitHub каждый настраивает самостоятельно. Docker установлен
для запуска по необходимости; эти инструкции не включают его в автозапуск
и не добавляют пользователя в группу `docker`.

Пакеты Intel-ноутбука устанавливайте по потребностям своего железа:

```bash
xargs -a packages/intel-laptop.txt -r sudo pacman -S --needed
```

## 2. Конфиги

Посмотреть список файлов, затем применить:

```bash
python3 scripts/apply.py
python3 scripts/apply.py --apply
```

Копирование заменяет перечисленные конфиги после резервного копирования.
`--terminal-only` ограничивает перенос терминалом; `--thinkbook` добавляет
настройки дисплея и камеры именно исходной модели. Используйте стандартный
путь `~/.config`. При ручном копировании также создайте приватные каталоги
`~/.cache/zsh/completions` и `~/.local/state/zsh` с правами `700`.

**Перед применением внутри уже работающей Umbriel-сессии** убедитесь, что
установлены нужные программы: композитор подхватывает конфиг при сохранении.
Полный перенос также задаёт палитру Noctalia; `--terminal-only` её не меняет.
Настройки из GUI могут перекрывать TOML: см.
[порядок загрузки Noctalia](https://docs.noctalia.dev/noctalia/configuration/).
`60-foot.toml` выбирает список встроенных шаблонов `["foot"]`; если у вас уже
есть другие шаблоны, добавьте их имена в этот список вручную.

Проверить и применить тему в запущенной Noctalia:

```bash
umbriel config validate
noctalia config validate
foot --check-config
noctalia msg config-reload
noctalia msg templates-apply
```

Откройте новый Foot через Super+Enter. Zsh используется только как shell Foot;
`chsh` не нужен. Prompt и подсказки не требуют сетевого соединения.
Большой completion kubectl генерируется один раз и обновляется при замене
бинарника. Первое построение кеша completion может быть медленнее следующих запусков.

## 3. Графическая сессия

Выберите **Umbriel** в установленном display manager. Из TTY запускайте
`start-umbriel` — штатный wrapper импортирует окружение сессии.
`general.autostart = ["noctalia"]` уже есть в конфиге композитора.
Подробнее: [запуск Umbriel](https://docs.noctalia.dev/umbriel/getting-started/).

На исходной машине используется Noctalia Greeter + greetd. Его установка,
системный конфиг и выбор display manager выполняются отдельно:
[документация Greeter](https://docs.noctalia.dev/greeter/).
`apply.py` не заменяет `/etc/greetd`, PAM или настройки другого display manager.

Для новой установки с NetworkManager и Bluetooth обычно нужны службы:

```bash
sudo systemctl enable --now NetworkManager.service bluetooth.service
sudo systemctl enable --now power-profiles-daemon.service
```

Выполняйте это только если именно эти службы выбраны для вашей системы.
PipeWire, WirePlumber и порталы работают в пользовательской сессии;
RTKit и UPower активируются через D-Bus.

## Откат

`apply.py --apply` сохраняет исходные файлы в
`~/.local/state/arch-noctalia-dotfiles/<дата-идентификатор>/`.
Для просмотра и выполнения отката:

```bash
python3 scripts/apply.py --restore "/путь/к/резервной-копии"
python3 scripts/apply.py --restore "/путь/к/резервной-копии" --apply
```

Откат восстанавливает старые файлы и удаляет те, которых раньше не было.
Он заменит и ваши последующие правки этих файлов — сначала просмотрите список.
Затем перезагрузите конфиг Noctalia и откройте новый терминал.
