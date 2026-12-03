#!/usr/bin/perl
# Qualify the package's actual matcher; no daemon or socket is started.
use strict;
use warnings;
use JSON::PP;
my ($library, $policy) = @ARGV;
die "usage: qualify-lan-allowlist.pl ABSOLUTE_MINISERV_LIB POLICY\n"
    unless defined($policy) && $library =~ m{^/};
require $library;
open my $file, '<', $policy or die $!;
my $settings = do { local $/; decode_json(<$file>) };
for my $case (['127.0.0.1', 1], ['::1', 1], ['10.1.3.83', 1],
              ['10.1.4.1', 0], ['fd36:5aa8:6971:1::83', 1],
              ['fd36:5aa8:6971:2::83', 0], ['192.0.2.1', 0]) {
    my @allow = split /\s+/, $settings->{allow};
    my $actual = miniserv::ip_match($case->[0], '10.1.0.50', @allow) ? 1 : 0;
    die "$case->[0]: expected $case->[1], observed $actual\n" if $actual != $case->[1];
    print "$case->[0] $actual\n";
}
