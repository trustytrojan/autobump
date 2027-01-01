# Autobump

An Aliucord plugin that automatically bumps DISBOARD listings.

## Use

In Aliucord, run `/autobump` in the server channel where DISBOARD is installed to enable
automatic bumps; run it again to disable them. The plugin sends the DISBOARD `/bump`
application command every 2 hours and 1 minute while Aliucord is running, and retries after
one minute if a request fails. It resumes automatically after restarting Aliucord.

> **Warning:** This automates a user account and may violate Discord's terms or lead to
> account restrictions. Use at your own risk.

## Download a built plugin

GitHub Actions builds the plugin on pushes and pull requests. To build on demand, open the
repository's **Actions** tab, choose **Build Aliucord plugin**, and select **Run workflow**.
Download the `Autobump-<commit>` artifact from the completed workflow run. The artifact
contains `Autobump.zip`, ready to install in Aliucord, and remains available for 14 days.

## Build locally

With Nix, enter the development shell from the repository root:

```sh
nix develop
./gradlew :plugins:Autobump:make
```

The plugin zip is written to `plugins/Autobump/builds/outputs/Autobump.zip`.
