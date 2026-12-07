#!/bin/bash
cd /mnt/aosp && source build/envsetup.sh
export SOONG_INCREMENTAL_ANALYSIS=false
lunch aosp_cf_x86_64_auto-trunk_staging-userdebug
HOME=/mnt/aosp/cvd_home launch_cvd --memory_mb=4096 --cpus=4 --report_anonymous_usage_stats=n
