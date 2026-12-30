# Source this to use the repo-local toolchain: `. ./env.sh`
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$R/.toolchain/bin:$R/.toolchain/llvm/bin:$PATH"
export BLOOD_CC="$(cygpath -w "$R/.toolchain/llvm/bin/clang.exe")"
