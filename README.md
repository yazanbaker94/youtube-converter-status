# Is my YouTube converter down? Open status data for YouTube to MP3 sites

Y2Mate, YTMP3, CnvMP3, SaveFrom and the rest come and go: domains move, get seized, or quietly turn into something else. This repository checks **15 popular YouTube to MP3 converter sites** and **8 TikTok and SoundCloud downloaders** (SnapTik, SSSTik, SaveTik, MusicallyDown, TikTokio, KlickAud, SoundCloudMP3.org, Scloud Downloader) every 3 hours and publishes the results as open data.

## Status right now

<!-- status:start -->
_Last checked 2026-12-28 11:33 UTC from GitHub Actions. Each name links to our page about that site, or to the overview of all of them. Live every 10 minutes: [audiofetcher.com/alternatives](https://audiofetcher.com/alternatives/)._

| Site | Status right now | Answered (24 h) | Details |
|---|---|---|---|
| [CnvMP3](https://audiofetcher.com/alternatives/cnvmp3-not-working/) | ❌ not answering | 0.0% | domain no longer exists (DNS) |
| [NoTube](https://audiofetcher.com/alternatives/notube-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [SaveFrom.net](https://audiofetcher.com/alternatives/savefrom-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [YTMP3](https://audiofetcher.com/alternatives/ytmp3-not-working/) | ↪️ redirects | 100.0% | → yt-to-mp3.sc |
| [Y2Mate](https://audiofetcher.com/alternatives/y2mate-shut-down/) | ⛔ shutdown notice | 100.0% | HTTP 200 |
| [YT1s](https://audiofetcher.com/alternatives/yt1s-shut-down/) | ⛔ shutdown notice | 100.0% | HTTP 200 |
| [Loader.to](https://audiofetcher.com/alternatives/loader-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [MP3Juices](https://audiofetcher.com/alternatives/) | ↪️ redirects | 100.0% | → tubidy.cc |
| [FLVTO](https://audiofetcher.com/alternatives/flvto-not-working/) | 🚫 no longer a converter | 100.0% | HTTP 200 |
| [2conv](https://audiofetcher.com/alternatives/2conv-not-working/) | 🚫 no longer a converter | 100.0% | HTTP 200 |
| [OnlineVideoConverter](https://audiofetcher.com/alternatives/) | ↪️ redirects | 100.0% | → google.com |
| [cobalt](https://audiofetcher.com/alternatives/cobalt-not-working/) | 🚫 no YouTube support | 100.0% | HTTP 200 |
| [EzMP3](https://audiofetcher.com/alternatives/ezmp3-not-working/) | ❌ not answering | 0.0% | domain no longer exists (DNS) |
| [SaveTube](https://audiofetcher.com/alternatives/) | ❌ not answering | 0.0% | domain no longer exists (DNS) |
| [X2Download](https://audiofetcher.com/alternatives/x2download-not-working/) | 🚫 no YouTube support | 100.0% | HTTP 200 |
| [SnapTik](https://audiofetcher.com/alternatives/snaptik-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [SSSTik](https://audiofetcher.com/alternatives/ssstik-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [SaveTik](https://audiofetcher.com/alternatives/savetik-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [MusicallyDown](https://audiofetcher.com/alternatives/) | ✅ answering | 100.0% | HTTP 200 |
| [TikTokio](https://audiofetcher.com/alternatives/) | ✅ answering | 100.0% | HTTP 200 |
| [KlickAud](https://audiofetcher.com/alternatives/klickaud-not-working/) | ✅ answering | 100.0% | HTTP 200 |
| [SoundCloudMP3.org](https://audiofetcher.com/alternatives/) | ↪️ redirects | 100.0% | → soundcloud.4kdownload.com |
| [Scloud Downloader](https://audiofetcher.com/alternatives/) | ✅ answering | 100.0% | HTTP 200 |
<!-- status:end -->

**What the states mean**
- **answering**: the website responded. It does *not* mean conversions work; this only checks the home page. A `403`, `429` or bot challenge also counts, because the server is up and protecting itself. So does a server that hangs up on automated checks while a browser gets in, as YTMP3 and MP3Juices have done since December 26, 2026.
- **redirects**: the site now sends visitors to a different domain, shown under Details.
- **shutdown notice**: the page shows a seizure or shutdown notice.
- **no longer a converter**: the domain answers but no longer offers a YouTube converter.
- **no YouTube support**: the site still works for other platforms but no longer accepts YouTube links.
- **not answering**: timeout, DNS failure or server error, twice in a row.

## Which YouTube to MP3 converters are safe to use, without pop-ups?

A site can answer and still bury you in advertising windows. On December 25 and 26, 2026 we put the same freely licensed film into **56 online converters**, in three rounds, each time in a fresh browser without an ad blocker, and wrote down what happened:

| What happened | Converters |
|---|---|
| ✅ **12 gave the MP3 without an advertising window** | aMP3 (amp3.cc), cnvmp3.dev, cnvmp3.live, cnvmp3.yt, Dirpy (dirpy.com), EasyConv (easyconv.com), EzMP3 (ezmp3.me), MP3Now (en.mp3now.com), MP3YT (mp3yt.is), OnlyMP3 (onlymp3.to), Yout (yout.com), YTSilo (ytsilo.com) |
| ⚠️ **12 gave the MP3 and opened windows to advertising** | flvto.link, ListenVid (listenvid.net), Loader.to (loader.to), MP3Juice (mp3juice.sc), SaveToMP3 (savetomp3.net), www-y2mate.com, y2-mate.sc, y2mate.biz.pl, YouTubeToMP3Convert (youtubetomp3convert.com), yt1s.click, YTMP3, ytmp3.nu |
| 🧍 **25 wanted a human check first**, which a script should not answer | 2conv.org, 5smp3.com, 9Convert (9convert.cc), cnvmp3.io, EzConv (ezconv.org), flvto.bid, flvto.co, kategrom.com, MP3Cow (mp3cow.com), NoTube (notube.net), OGMP3 (ogmp3.com), PureYT (pureyt.com), RaptorDownloader (raptordownloader.com), SaveFrom (savefrom.net), ssyoutube.si, y2mate.com.co, y2mate.is, y2mate.tw, YouAreTube (youaretube.com), yt1s.com.co, yt1s.fr, yt1ss.org, ytmp3.mobi, ytmp3.wf, YTMP3Hub (ytmp3hub.com) |
| ❌ **7 gave no file** | BigConv (bigconv.com), ClipConverter (clipconverter.cc), GettVid (gettvid.com), VideoGrabber (videograbber.net), X2Convert (x2convert.com), YouTubePrint (youtubeprint.com), YTop1 (ytop1.com) |

Corrected on December 27, 2026: 2conv.org, 9Convert, flvto.bid, PureYT, ytmp3.mobi, ytmp3.wf and YTMP3Hub had stood under "no file". They check visitors behind the page, which itself only shows an error or "LOADING". A real person may well get through.

That is what we saw in our visits, not a promise about yours: these sites change their advertising every day. Seconds per song, advertising companies, look-alike Download buttons and questions such as "Is Y2Mate safe?": **[the whole test](https://audiofetcher.com/research/safe-youtube-to-mp3-converters/)** ([CSV](https://audiofetcher.com/research/safe-youtube-to-mp3-converters/results.csv)).

### Closed in your country?

Some converters turn visitors away because of the country they come from. We asked through home internet connections on December 26, 2026:

| Visitors from | Turned away by | Which ones |
|---|---|---|
| United Kingdom | 11 of 56 | cnvmp3.io, EzConv, MP3Juice, SaveFrom, www-y2mate.com, y2-mate.sc, y2mate.com.co, yt1s.fr, YTMP3, ytmp3.mobi and ytmp3.nu |
| Spain | 10 of 56 | BigConv, cnvmp3.io, EzConv, MP3Juice, MP3Now, y2-mate.sc, YouAreTube, YTMP3, ytmp3.mobi and ytmp3.nu |
| Canada | 4 of 56 | SaveFrom, y2-mate.sc, YTMP3 and ytmp3.nu |
| Germany | 4 of 56 | MP3Juice, y2-mate.sc, YTMP3 and ytmp3.nu |
| United States | 2 of 56 | SaveFrom and yt1s.fr |
| Italy | 2 of 56 | BigConv and YTMP3Hub |
| France | 1 of 56 | MP3Now |
| India, Brazil, Mexico, South Korea and Japan | None | We found none that turns visitors away. |

### Where did they go?

- **CnvMP3**: cnvmp3.com has been offline since December 12, 2026. New sites with the same name are not the old one. [What we know](https://audiofetcher.com/alternatives/cnvmp3-not-working/)
- **EzMP3**: goes on under the name EzConv; ezmp3.me is a separate converter. [Which of its addresses is real](https://audiofetcher.com/alternatives/ezmp3-not-working/)
- **Y2Mate and YT1s**: closed by the music industry's association IFPI in October 2025; what uses the name today are copies. [What happened](https://audiofetcher.com/alternatives/y2mate-shut-down/)
- **YTMP3**: works, but not for visitors from every country, and its address keeps changing. [Its addresses since 2025](https://audiofetcher.com/alternatives/ytmp3-not-working/)

## Data

| File | What it is |
|---|---|
| [`data/latest.json`](data/latest.json) | The latest check of every site, with 24-hour uptime |
| [`data/daily.json`](data/daily.json) | Per-day counts per site: checks, answers, states, HTTP codes and redirect targets |

A faster live feed (every 10 minutes, from a server in Canada) is at `https://audiofetcher.com/status/converters.json`, and the explanation pages are at **[audiofetcher.com/alternatives](https://audiofetcher.com/alternatives/)**.

**The test of 56 converters** as a table: [results.csv](https://audiofetcher.com/research/safe-youtube-to-mp3-converters/results.csv). **The converters that 92 "best converter" lists recommend**, and which of them still exist: [addresses.csv](https://audiofetcher.com/research/best-youtube-to-mp3-converters/addresses.csv) ([about it](https://audiofetcher.com/research/best-youtube-to-mp3-converters/)).

**Monthly reports:** [audiofetcher.com/reports](https://audiofetcher.com/reports/) sums up which converters worked, moved or disappeared each month. <!-- report:start -->Latest: [State of YouTube Converters, November 2026](https://audiofetcher.com/reports/youtube-converters-2026-11/) ([CSV](https://audiofetcher.com/reports/youtube-converters-2026-11/data.csv)).<!-- report:end -->

## Run it yourself

```bash
python check.py
```

Python 3.9+ with no dependencies. It writes `data/latest.json`, `data/daily.json` and the table above. To change which sites are checked, edit `TARGETS` in `check.py`.

## Method and limits

- One `GET` of each home page per run, with an honest User-Agent that links to this repository, from GitHub's servers.
- A site can answer while its converter fails (YouTube blocks, broken backends), so "answering" is an upper bound.
- Results depend on where the check runs from: a site blocked in one country may work in another.
- Facts about what happened to each site (IFPI's closure of Y2Mate in October 2025, court-ordered blocks and so on) are sourced on the linked pages.

## License

- Code: [MIT](LICENSE)
- Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit "AudioFetcher (audiofetcher.com)" with a link.

Maintained by [AudioFetcher](https://audiofetcher.com/), an ad-free YouTube to MP3 converter. Disclosure: AudioFetcher is itself a converter, so it isn't in this list; the checks are the same for every site above.
