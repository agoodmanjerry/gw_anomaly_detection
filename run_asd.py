#!/bin/python
import os
import yaml
from gw_anomaly_detection.data.fetch_data import fetch_data
from gw_anomaly_detection.data.s3_utils import S3_session

def main():
    # Read config
    with open("./asd_config.yaml", "r") as file:
        config = yaml.safe_load(file)

    sample_rate = config['sample_rate']
    data_cache = config['data_cache']
    asd_cache = config['asd_cache']

    # Downloading segments
    if not os.path.exists(asd_cache):
        os.mkdir(asd_cache)

    s3 = S3_session(config['s3'])
    bucket = config['s3']['bucket']
    seg_files = s3.ls_objects(Bucket=bucket, Prefix="Segments", Silent=True)
    for seg_file in seg_files:
        # print(seg_file)
        download_file = seg_file.split(f"s3://{bucket}/")[1]
        # print(download_file)
        target_name = seg_file.split('/')[-1]
        target_file = f"{data_cache}/{target_name}"
        s3.download(
            file=download_file,
            target_file=target_file,
        )

    # Fetch open data and estimate asds

if __name__ == "__main__":
    main()