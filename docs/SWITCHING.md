# Moving to GrapheneOS or LineageOS

Last updated: 29 December 2026. Based on both projects' own published pages. We
haven't installed either one for this guide.

## Do you need to switch?

**Probably not, if this is only about Claude.** Deleting the app and
[using claude.ai in a browser](BROWSER.md) takes the app's code off the phone you
already have, for free, in a few minutes.

Switching also **doesn't fix the Claude app**. Install the same app on a new
system and the same code comes with it. Switch because you want more control
over your phone in general.

**iPhones can't run either system.** Leaving iPhone means getting another phone.

## Compare them

| | GrapheneOS | LineageOS |
|---|---|---|
| Best for | Stronger privacy and security | Keeping older phones going, more choice |
| Phones | Google Pixel, 6a and newer | Hundreds of models from many makers |
| Startup protection | The installer relocks the phone, so changes to the system are detected | Usually left unlocked. The project warns that relocking can make a phone unusable |
| Google apps | Optional, run with the same limits as other apps | Not included. Add-on packages aren't supported by LineageOS |
| Blocking an app's internet access | Built-in Network permission | Not checked for this guide |
| Bank and payment apps | Many work, some don't | Often harder, as it doesn't hide that the phone is unlocked |
| Installing | Guided installer in a web browser | Steps differ for each phone |

**Our suggestion:** if privacy or security is the reason, choose GrapheneOS on a
supported Pixel. An unlocked phone gives less protection if someone gets hold
of it, so LineageOS suits people who understand that trade-off.

## Choosing a phone

**GrapheneOS** can only be fully secure while Google supports the phone. Its
published minimum support dates:

| Pixel | Supported until at least |
|---|---|
| 11 series (GrapheneOS support is experimental) | August 2033 |
| 10a / other 10 models | March 2033 / August-October 2032 |
| 9a / other 9 models | April 2032 / August 2031 |
| 8a / 8 and 8 Pro | May 2031 / October 2030 |
| Fold, Tablet, 7a | May-June 2028 |
| 7 and 7 Pro | October 2027 |
| 6a | July 2027 |
| 6 and 6 Pro | Ended October 2026. Don't buy one for this |

- **Avoid phones sold by a carrier.** Many can't be unlocked. Ask the seller to
  confirm that "OEM unlocking" can be turned on.
- **LineageOS:** find your exact model on the
  [official device list](https://wiki.lineageos.org/devices/) before buying.
  Similar names can be different phones.
- Avoid phones sold with a system already installed, and paid "installers".
  Both systems are free. Install it yourself, or ask someone you trust.

## Before you start

**Installing either one erases the phone.** On GrapheneOS, both unlocking and
relocking wipe it.

1. Use a spare phone if you can, and keep the old one until everything works.
2. Back up photos, contacts and files, then **open the backup to check it**.
3. Move your two-factor login codes, passkeys and password manager. This is the
   easiest way to lock yourself out.
4. Save chats from apps such as WhatsApp and Signal using their own transfer
   tools.
5. Ask your carrier about moving your SIM or eSIM.
6. Check that your bank, payment, work, health and transport apps will work.
7. On a work or school phone, stop and ask IT.

**Leaving iPhone?** Also:

- Deregister iMessage before moving your number, or texts may not reach you.
  [Apple's checklist](https://support.apple.com/en-us/109511) links to the steps.
- iMessage, FaceTime, Apple Watch and many App Store purchases won't move over.
- Keep the iPhone until you've moved everything. Before selling it, follow
  the rest of that checklist.

## Install

Only use the official guides, and follow them line by line. Instructions copied
elsewhere, including here, go out of date and can break a phone.

**GrapheneOS:** [grapheneos.org/install/web](https://grapheneos.org/install/web)

- You need a good USB cable and a supported computer or Android phone. Arch,
  Debian, Ubuntu, Windows, macOS and ChromeOS are all listed.
- **Don't skip "Locking the bootloader".** It turns on the startup protection.
- Leave the option to disable OEM unlocking ticked at the end of setup.
- Follow the guide's verification step to confirm the system is genuine.

**LineageOS:** [wiki.lineageos.org/devices](https://wiki.lineageos.org/devices/)

- Pick your exact model and follow only that model's guide.
- If you want Google apps, install them **right after** LineageOS and before
  starting it for the first time. Otherwise you'll need to erase it again.
- Don't relock the phone afterwards unless you've read the
  [project's warning](https://wiki.lineageos.org/faq.html).

## Using Claude afterwards

- **Use claude.ai in the browser.** That avoids the app on any phone.
- If you do want the app on GrapheneOS, a separate user profile keeps it away
  from your other apps and data. Turn off permissions it doesn't need. It needs
  Network access to work.
- Neither system makes you anonymous. Anthropic still has your account, and
  data already sent isn't erased.

## If something goes wrong

Don't keep trying random fixes. Use the official
[GrapheneOS](https://grapheneos.org/contact) or
[LineageOS](https://wiki.lineageos.org/) help. GrapheneOS's install guide also
explains how to go back to Google's original system.

## Sources

- GrapheneOS: [supported phones and dates](https://grapheneos.org/faq),
  [web installer](https://grapheneos.org/install/web),
  [features](https://grapheneos.org/features), [bank apps](https://grapheneos.org/usage)
- LineageOS: [questions and warnings](https://wiki.lineageos.org/faq.html),
  [Google apps](https://wiki.lineageos.org/gapps/),
  [bank app checks](https://www.lineageos.org/PlayIntegrity/)

We read these from the projects' public website files, dated 29 December 2026.
The advice on carriers, chats, two-factor codes and iPhone features is general
knowledge.
