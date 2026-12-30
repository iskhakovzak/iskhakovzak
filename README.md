<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" width="100%" alt="WSZR">
</picture>

### I fix small, wrong things in software that a lot of people use.

I reproduce the bug, find the cause and send a fix with a test. So far <!-- count -->14<!-- /count --> of my pull requests have been merged into <!-- projects -->14<!-- /projects --> open-source projects.

Below, the plain text is what the program got wrong. The red pen is what my pull request changed.

<div>
<a href="https://github.com/harry0703/MoneyPrinterTurbo/pull/2088"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/moneyprinterturbo-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/moneyprinterturbo-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/moneyprinterturbo-dark.svg">
  <img src="assets/moneyprinterturbo-light.svg" width="100%" alt="MoneyPrinterTurbo: captions broke after “Dr.” and “U.S.”. The red pen adds the missing periods and joins the pieces.">
</picture></a>
<a href="https://github.com/pcottle/learnGitBranching/pull/1568"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/learngitbranching-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/learngitbranching-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/learngitbranching-dark.svg">
  <img src="assets/learngitbranching-light.svg" width="100%" alt="learnGitBranching: amending a merge commit dropped its second parent. The red pen draws the line back.">
</picture></a>
<a href="https://github.com/linshenkx/prompt-optimizer/pull/428"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/prompt-optimizer-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/prompt-optimizer-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/prompt-optimizer-dark.svg">
  <img src="assets/prompt-optimizer-light.svg" width="100%" alt="prompt-optimizer: editing a value in the table glued its lines together. The red pen puts the line break back.">
</picture></a>
<a href="https://github.com/symfony/symfony/pull/71018"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/symfony-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/symfony-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/symfony-dark.svg">
  <img src="assets/symfony-light.svg" width="100%" alt="Symfony: URLs with Thai, Hindi or Arabic marks in the query were refused. The red pen turns “invalid” into “valid”.">
</picture></a>
<a href="https://github.com/thedotmack/claude-mem/pull/8521"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/claude-mem-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/claude-mem-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/claude-mem-dark.svg">
  <img src="assets/claude-mem-light.svg" width="100%" alt="claude-mem: a Windows path lost the letter n, so an agent’s prompt passed for the owner’s. The red pen puts the letter back.">
</picture></a>
<a href="https://github.com/dolanmiu/docx/pull/4130"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="assets/docx-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="assets/docx-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/docx-dark.svg">
  <img src="assets/docx-light.svg" width="100%" alt="docx: the dots in 1 + 2 + … + n sat on the baseline. The red pen lifts them to the middle of the line.">
</picture></a>
</div>

### Everything merged so far

<!-- list -->

- **MoneyPrinterTurbo** ★ 151k<br>Captions broke after “Dr.” and “U.S.”, and in Chinese and Japanese inside numbers such as 3.14. [#2088](https://github.com/harry0703/MoneyPrinterTurbo/pull/2088)
- **claude-mem** ★ 124k<br>Windows paths and tabs hid that an agent wrote a prompt, so it was exported as the owner’s words. [#8521](https://github.com/thedotmack/claude-mem/pull/8521)
- **CowAgent** ★ 48k<br>Japanese and UTF-16 text files came back as gibberish, with a success status. [#4786](https://github.com/zhayujie/CowAgent/pull/4786)
- **react-hook-form** ★ 44k<br>An option passed as `undefined` replaced its default, so an error stayed on screen while the user corrected the field. [#14304](https://github.com/react-hook-form/react-hook-form/pull/14304)
- **prompt-optimizer** ★ 44k<br>Editing a multi-line value in the table removed its line breaks and saved it as one line. [#428](https://github.com/linshenkx/prompt-optimizer/pull/428)
- **vuetify** ★ 41k<br>The one-time-code field never reported that it was complete with some mobile keyboards. [#23590](https://github.com/vuetifyjs/vuetify/pull/23590)
- **learnGitBranching** ★ 34k<br>Amending a merge commit turned it into an ordinary one, so the merged branch dropped out of the history. [#1568](https://github.com/pcottle/learnGitBranching/pull/1568)
- **symfony** ★ 31k<br>The URL check refused Thai, Hindi and other scripts with combining marks in the query and the fragment. [#71018](https://github.com/symfony/symfony/pull/71018)
- **MagicMirror** ★ 24k<br>The weather showed a north wind when the direction was unknown. [#4462](https://github.com/MagicMirrorOrg/MagicMirror/pull/4462)
- **SingleFile** ★ 23k<br>One invalid pattern in the settings stopped every page from being saved. [#2114](https://github.com/gildas-lormeau/SingleFile/pull/2114)
- **apprise** ★ 18k<br>HTML messages without a `<body>` tag lost their text or were not sent at all. [#2109](https://github.com/caronc/apprise/pull/2109)
- **electerm** ★ 16k<br>An XMODEM upload over a noisy line could leave a damaged file while both sides reported success. [#5180](https://github.com/electerm/electerm/pull/5180)
- **jc** ★ 8.7k<br>Crontab variables that start with a digit were read as schedules. [#1122](https://github.com/kellyjonbrazil/jc/pull/1122)
- **docx** ★ 6k<br>In LaTeX formulas, `\dots` between operators was written on the baseline instead of centered. [#4130](https://github.com/dolanmiu/docx/pull/4130)

<!-- /list -->

Stars are those of the project. The list updates itself once a day from [GitHub search](https://github.com/search?q=is%3Apr+is%3Amerged+author%3Aiskhakovzak+-user%3Aiskhakovzak&type=pullrequests).

### What I work with

The fixes above are in TypeScript, JavaScript, Python and PHP. My own projects run on React, Node.js and PostgreSQL.
