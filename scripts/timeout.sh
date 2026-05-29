#!/usr/bin/env bash
# Portable timeout for macOS (no coreutils `timeout` / `gtimeout`).
# Forks the command, kills it (TERM then KILL) if it overruns, and returns
# exit code 124 on timeout (matching GNU coreutils `timeout`).
#
# Usage: scripts/timeout.sh <seconds> <command> [args...]
set -euo pipefail

if [ "$#" -lt 2 ]; then
    echo "usage: timeout.sh <seconds> <command> [args...]" >&2
    exit 2
fi

exec perl - "$@" <<'PERL'
my $secs = shift @ARGV;
my $pid  = fork();
die "fork failed: $!" unless defined $pid;
if ($pid == 0) {
    exec @ARGV or die "exec failed: $!";
}
$SIG{ALRM} = sub {
    kill 'TERM', $pid;
    select(undef, undef, undef, 2);   # grace period
    kill 'KILL', $pid;
    exit 124;
};
alarm $secs;
waitpid $pid, 0;
my $code = $?;
alarm 0;
exit($code >> 8) if ($code & 127) == 0;
exit(128 + ($code & 127));
PERL
