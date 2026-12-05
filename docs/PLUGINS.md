# Kiwi OS plugins

A plugin is a small add-on with a button in the top bar. Kiwi OS has six
official plugins in the Kiwi Store (Plugins tab): **Kiwi AI**, the
**Screen Recorder**, **Quick Translate**, **Speed Test**, **Network Usage** and **VPN**. You can also make your own.

Nothing is installed until you choose it. Removing a plugin gives all its
space back.

| Plugin | Download | What it adds |
|---|---|---|
| Kiwi AI, Small | about 1.4 GB | Qwen3.5 2B model + llama.cpp engine (about 46 MB) |
| Kiwi AI, Large | about 3.1 GB | Qwen3.5 4B model + the same engine |
| Screen Recorder | about 30 MB (82 MB on disk) | wf-recorder from Debian |
| Quick Translate | about 160 MB (250 MB on disk) | CTranslate2 engine + English→French and French→English models |
| Speed Test | nothing (a few KB, part of Kiwi OS) | a test talks to speed.cloudflare.com and uses up to 250 MB of data |
| Network Usage | nothing (a few KB, part of Kiwi OS) | reads the system's network counters |
| VPN | less than 1 MB (about 4 MB on disk) | OpenVPN and its NetworkManager plugin, from Debian |

## Where plugins live

| Folder | What |
|---|---|
| `/usr/share/kiwi/plugins/ID/` | Official plugins. A few KB each, part of Kiwi OS. They only appear once installed from the Store. |
| `/var/lib/kiwi/plugins/ID/` | What the Store downloaded for an official plugin (the AI model, for example), plus `installed.json`. |
| `~/.local/share/kiwi/plugins/ID/` | Your own plugins, installed from a `.kiwiplugin` file. |
| `~/.local/share/kiwi/plugin-data/ID/` | A folder where a plugin can keep its own files. |

## Make your own plugin

A plugin is a folder with a `plugin.json` and, usually, a script. Here is a
complete example: a button that shows the battery level and opens the
power settings when clicked.

`battery/plugin.json`:

```json
{
 "id": "battery",
 "name": "Battery",
 "name_fr": "Batterie",
 "description": "Shows the battery level in the top bar.",
 "description_fr": "Affiche le niveau de la batterie dans la barre du haut.",
 "version": "1.0",
 "author": "Your Name",
 "bar": {
  "icon": "zap",
  "tooltip": "Battery",
  "status": "./battery.sh",
  "click": "kiwi-settings --page about"
 }
}
```

`battery/battery.sh` (make it executable):

```sh
#!/bin/sh
level=$(cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n 1)
# no battery (a desktop computer): show nothing
[ -n "$level" ] || { echo '{"text": ""}'; exit 0; }
printf '{"text": "%s %%", "tooltip": "Battery: %s %%"}\n' "$level" "$level"
```

Then zip the folder and rename the zip:

```sh
zip -r battery.kiwiplugin battery
```

Double-click `battery.kiwiplugin`, or open the Kiwi Store, then
**Plugins > Install from File…**. Kiwi OS shows a warning first, because a
plugin can run programs as you.

### plugin.json

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | Lowercase letters, digits and `-`, up to 40 characters. It must match the folder name. |
| `name`, `name_fr` | `name` | The plugin's name (`_fr`: in French). |
| `description`, `description_fr` | no | One or two sentences. |
| `version`, `author` | no | Shown in the Store. |
| `start` | no | A command run at login and right after installing. |
| `stop` | no | A command run before the plugin is removed. |
| `bar` | no | The top-bar button (see below). Without it, the plugin has no button. |

`bar`:

| Key | Meaning |
|---|---|
| `icon` | A Kiwi Icons name: `sparkles`, `bot`, `circle-dot`, `square`, `video`, `puzzle`, `cloud`, `clipboard`, `music`, `timer`, `star`, `heart`, `zap`, `terminal`, `globe`, `calendar`, `message-circle`, `bookmark`, `camera`, `sun`, `moon`, `mic`, `cpu`, `coffee`, `gauge`, `arrow-down-up`, `languages`, `shield`, `shield-check`. |
| `text` | Text to show instead of an icon (up to 12 characters). |
| `tooltip`, `tooltip_fr` | Shown when you hover over the button. |
| `status` | A command that prints one line of JSON: `{"text": "...", "tooltip": "...", "class": "..."}`. Every key is optional. `class` can be `active` (red, for "recording" or "on") or `busy` (dimmed). |
| `stream` | `true`: the `status` command keeps running and prints a new JSON line each time the button should change (a live value, for example). Lighter than running a command every second. |
| `click`, `right_click`, `middle_click`, `scroll_up`, `scroll_down` | Commands for each mouse action. |

Commands run with `sh`, as you, in the plugin's folder, with these
variables:

| Variable | Value |
|---|---|
| `KIWI_PLUGIN_ID` | The plugin's id. |
| `KIWI_PLUGIN_DIR` | The plugin's folder. |
| `KIWI_PLUGIN_DATA` | `~/.local/share/kiwi/plugin-data/ID`, created for you. |
| `KIWI_PLUGIN_STATE` | `/var/lib/kiwi/plugins/ID` (official plugins' downloads). |

The button's status is read once when the bar starts. To update it (for a
timer, say), run `kiwi-plugins refresh ID`, or use `"stream": true`.

A stream example, a clock with seconds (`status` is `./clock.sh`):

```sh
#!/bin/sh
while :; do
	printf '{"text": "%s"}\n' "$(date +%H:%M:%S)"
	sleep 1
done
```

### Rules

- Up to 12 plugin buttons are shown.
- An id that an official plugin already uses gets a `my-` prefix.
- A `.kiwiplugin` file must not contain absolute paths, `..` or symbolic
  links; Kiwi OS refuses it otherwise.

## The kiwi-plugins command

```text
kiwi-plugins list                 installed plugins (JSON)
kiwi-plugins bar                  rewrite the top bar's buttons and reload the bar
kiwi-plugins status ID            the button's text (run by the top bar)
kiwi-plugins stream ID            the same for "stream" plugins (one line per update)
kiwi-plugins run ID ACTION        click, right_click, middle_click, scroll_up, scroll_down
kiwi-plugins refresh ID           ask the top bar to read the button's status again
kiwi-plugins start                run every plugin's "start" command (at login)
kiwi-plugins start-one ID         run one plugin's "start" command
kiwi-plugins stop ID              run one plugin's "stop" command
kiwi-plugins install-file FILE    install your own plugin (asks first)
kiwi-plugins remove ID            remove one of your own plugins
```

## How the VPN works

- The VPN is [Riseup VPN](https://riseup.net/vpn), run by
  [Riseup](https://riseup.net), a non-profit collective funded by
  donations. It is free, needs no account and shows no ads. Riseup says it
  keeps no log of IP addresses or of the sites you visit, only that a
  connection happened on a given day
  ([Riseup's VPN help](https://riseup.net/vpn)). Please consider
  [a donation](https://riseup.net/donate) if you use it a lot.
- When you turn it on, the plugin asks Riseup's API
  (`api.black.riseup.net`) for the list of servers and an anonymous key
  (a client certificate, valid for a few weeks; a new one is fetched 3 days
  before it ends). Nothing about you is sent. The API's certificate is
  checked against Riseup's own certificate authority, shipped with the
  plugin (`riseup-ca.crt`); if Riseup ever renews it, the new one is
  fetched from riseup.net over a normal, verified HTTPS link.
- It then creates a NetworkManager OpenVPN connection named **Kiwi VPN**,
  private to your user account, and starts it. The server must prove
  its name with a server certificate from Riseup's authority
  (`remote-cert-tls server`, `verify-x509-name`). Traffic is encrypted with
  AES-256-GCM. While the VPN is on, only its DNS servers are used, so the
  names of the sites you visit don't leak to your internet provider.
- **Location**: *Closest* picks the place whose time zone is nearest to
  your computer's (nothing is sent to find out where you are). Riseup has
  servers in Paris, Amsterdam, Montreal, New York, Seattle and Miami.
- The key, the server list and your settings are kept in
  `~/.local/share/kiwi/plugin-data/vpn` (readable only by you). Removing
  the plugin deletes the connection and the key.
- What a VPN does not do: it hides your address from websites and hides
  which sites you visit from your internet provider, but it doesn't make
  you anonymous to sites where you log in, and it doesn't block trackers.
  If the VPN drops, NetworkManager tries to reconnect; in the meantime
  traffic goes through your normal connection (there is no kill switch).

## How Quick Translate works

- The Store downloads the [CTranslate2](https://github.com/OpenNMT/CTranslate2)
  engine (version 4.9.1, MIT, the Python wheel from PyPI) and two
  [OPUS-MT](https://github.com/Helsinki-NLP/Opus-MT) models (English→French and
  French→English, CC BY 4.0) as packaged by
  [Argos Translate](https://github.com/argosopentech/argos-translate). Only
  the parts needed to translate are kept (no PyTorch).
- Select text in any app and click the button: it is translated at once.
  Kiwi OS guesses whether the text is English or French; the ⇄ button
  swaps the languages (and translates the result back).
- Everything runs on the computer. The models are loaded on first use and
  unloaded 10 minutes after you close the panel.

## How Kiwi AI works

- The Store downloads the [llama.cpp](https://github.com/ggml-org/llama.cpp)
  server (release b12986, Linux x64) and one model, a
  [Qwen3.5](https://huggingface.co/bartowski/Qwen_Qwen3.5-2B-GGUF) GGUF file
  (Q4_K_M). Each download is checked against a SHA-256 checksum in the
  catalog.
- Clicking the button opens the chat panel. The engine starts then and
  listens on `127.0.0.1` only, so nothing leaves the computer. It stops
  10 minutes after you close the panel, so the model only uses memory while
  you use it.
- The assistant can find files and read system information on its own. For
  anything that changes something (open an app or a file, change the style,
  the volume or the wallpaper, take a screenshot, open Settings), it shows
  a card and waits for you to click **Allow**.
- On a computer without a recent processor, or in a virtual machine without
  hardware acceleration, answers can be slow.
