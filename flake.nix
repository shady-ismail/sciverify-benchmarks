# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
{
  description = "SciVerify-Benchmarks — Deterministic ACM Artifact Evaluation v2.1 & CODECHECK v2.0 reproducibility environment (Python 3.12 + Z3 + SciVerify)";

  inputs = {
    # Pinned nixos-25.05 revision (default python3 == python312, prebuilt binary cache for z3-solver/numpy/matplotlib)
    nixpkgs.url = "github:NixOS/nixpkgs/ac62194c3917d5f474c1a844b6fd6da2db95077d";
    # Pinned SciVerify engine revision matching Dockerfile and CODECHECK v2.0 baseline
    sciverify-src = {
      url = "github:shady-ismail/sciverify/f169a6742cec00b26b046a4c4b9b9419388f6b75";
      flake = false;
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      sciverify-src,
    }:
    let
      supportedSystems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
        "x86_64-darwin"
      ];
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
    in
    {
      packages = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
          pyPkgs = pkgs.python3Packages;

          sciverify = pyPkgs.buildPythonPackage {
            pname = "sciverify";
            version = "0.3.1";
            pyproject = true;
            src = sciverify-src;
            build-system = [ pyPkgs.setuptools ];
            nativeBuildInputs = [ pyPkgs.pythonRelaxDepsHook ];
            dependencies = [
              pyPkgs.numpy
              pyPkgs.z3-solver
            ];
            # nixpkgs' z3-solver provides the z3 Python module via pkgs.z3 without pip dist-info
            pythonRemoveDeps = [ "z3-solver" ];
            doCheck = false;
            pythonImportsCheck = [
              "sciverify"
              "sciverify.engine"
              "z3"
            ];
            meta = with pkgs.lib; {
              description = "Adversarial verification engine for scientific Python";
              homepage = "https://github.com/shady-ismail/sciverify";
              license = licenses.mit;
            };
          };

          pythonEnv = pkgs.python3.withPackages (ps: [
            ps.numpy
            ps.matplotlib
            ps.pytest
            ps.pyyaml
            ps.z3-solver
            sciverify
          ]);

          mkRunner =
            name: scriptBody:
            pkgs.writeShellApplication {
              inherit name;
              runtimeInputs = [
                pythonEnv
                pkgs.coreutils
              ];
              text = ''
                set -euo pipefail
                WORK_TMP="$(mktemp -d)"
                trap 'rm -rf "$WORK_TMP"' EXIT
                export PYTHONDONTWRITEBYTECODE=1
                export PYTHONUNBUFFERED=1
                export MPLBACKEND=Agg
                export MPLCONFIGDIR="$WORK_TMP/matplotlib"
                export SOURCE_DATE_EPOCH=1796083200
                export PYTHONPATH="${self}''${PYTHONPATH:+:$PYTHONPATH}"
                cd "${self}"
                ${scriptBody}
              '';
            };
        in
        {
          inherit sciverify pythonEnv;
          default = pythonEnv;

          kick-the-tires = mkRunner "sciverify-ae-kick-the-tires" ''
            python3 "${self}/scripts/ae_kick_the_tires.py"
          '';

          reproduce = mkRunner "sciverify-ae-reproduce" ''
            OUT_DIR="''${1:-$WORK_TMP/ae_outputs}"
            python3 "${self}/reproduce.py" \
              --out "$OUT_DIR" \
              --check "${self}/outputs/EXPECTED_CHECKSUMS.json"
          '';

          test = mkRunner "sciverify-ae-test" ''
            python3 -m pytest -v -o "cache_dir=$WORK_TMP/pytest_cache" "${self}/tests"
          '';
        }
      );

      apps = forAllSystems (system: {
        kick-the-tires = {
          type = "app";
          program = "${self.packages.${system}.kick-the-tires}/bin/sciverify-ae-kick-the-tires";
        };
        reproduce = {
          type = "app";
          program = "${self.packages.${system}.reproduce}/bin/sciverify-ae-reproduce";
        };
        test = {
          type = "app";
          program = "${self.packages.${system}.test}/bin/sciverify-ae-test";
        };
        default = self.apps.${system}.kick-the-tires;
      });

      devShells = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
        in
        {
          default = pkgs.mkShell {
            packages = [
              self.packages.${system}.pythonEnv
              pkgs.gnumake
            ];
            shellHook = ''
              export PYTHONDONTWRITEBYTECODE=1
              export PYTHONUNBUFFERED=1
              export MPLBACKEND=Agg
              export SOURCE_DATE_EPOCH=1796083200
            '';
          };
        }
      );

      checks = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
        in
        {
          acm-ae-hermetic = pkgs.runCommand "sciverify-benchmarks-acm-ae-check"
            {
              nativeBuildInputs = [ self.packages.${system}.pythonEnv ];
            }
            ''
              set -euo pipefail
              export HOME="$TMPDIR"
              export PYTHONDONTWRITEBYTECODE=1
              export PYTHONUNBUFFERED=1
              export MPLBACKEND=Agg
              export MPLCONFIGDIR="$TMPDIR/matplotlib"
              export SOURCE_DATE_EPOCH=1796083200
              export PYTHONPATH="${self}"
              cd "${self}"
              python3 "${self}/scripts/ae_kick_the_tires.py"
              python3 "${self}/reproduce.py" --out "$TMPDIR/ae_outputs" --check "${self}/outputs/EXPECTED_CHECKSUMS.json"
              python3 -m pytest -v -o "cache_dir=$TMPDIR/pytest_cache" "${self}/tests"
              mkdir -p "$out"
              cp "$TMPDIR/ae_outputs/reproduction_report.json" "$out/reproduction_report.json"
            '';
        }
      );
    };
}
