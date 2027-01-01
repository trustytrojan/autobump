{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      supportedSystems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
      pkgsFor = system: import nixpkgs {
        inherit system;
        config.android_sdk.accept_license = true;
      };
      androidSdkFor = pkgs: pkgs.androidenv.composeAndroidPackages {
        platformVersions = [ "36" ];
        buildToolsVersions = [ "36.0.0" ];
        includeEmulator = false;
        includeSystemImages = false;
      };
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = pkgsFor system;
          androidSdk = androidSdkFor pkgs;
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              jdk21
              androidSdk.androidsdk
              git
              unzip
              zip
            ];
            ANDROID_HOME = "${androidSdk.androidsdk}/libexec/android-sdk";
            ANDROID_SDK_ROOT = "${androidSdk.androidsdk}/libexec/android-sdk";
          };
        });
    };
}