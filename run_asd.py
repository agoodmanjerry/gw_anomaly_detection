#!/bin/python
import os
import yaml
from gw_anomaly_detection.data.fetch_data import fetch_data
from gw_anomaly_detection.data.s3_utils import S3_session

def main():
    # Read config
    with open("./asd_config.yaml", "r") as file:
        config = yaml.safe_load(file)

    ifo = "H1"
    run = "O3a"
    sample_rate = config['sample_rate']
    data_cache = config['data_cache']
    asd_cache = config['asd_cache']

    # Downloading segments
    if not os.path.exists(data_cache):
        os.mkdir(data_cache)
    if not os.path.exists(asd_cache):
        os.mkdir(asd_cache)

    s3 = S3_session(config['s3'])
    bucket = config['s3']['bucket']
    seg_files = s3.ls_objects(Bucket=bucket, Prefix="Segments", Silent=True)
    for seg_file in seg_files:
        download_file = seg_file.split(f"s3://{bucket}/")[1]
        target_name = seg_file.split('/')[-1]
        target_file = f"{data_cache}/{target_name}"
        s3.download(
            file=download_file,
            target_file=target_file,
        )

    with open(f"{data_cache}/{ifo}-{run}_segments.txt", 'r') as file:
        lines = file.readlines()
        segs = []
        for line in lines:
            info = line.strip().split(' ')
            start = float(info[0])
            end = float(info[1])
            segs.append((start, end))

    print(len(segs))

    # Fetch open data and estimate asds

if __name__ == "__main__":
    main()