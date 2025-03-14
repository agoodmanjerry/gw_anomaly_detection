#!/bin/python
import os
import glob
import yaml
import h5py
import numpy as np
import argparse
from gw_anomaly_detection.data.fetch_data import fetch_data
from gw_anomaly_detection.data.s3_utils import S3_session

parser = argparse.ArgumentParser()

parser.add_argument('--ifo', type=str, help="The GW detector to run omicron.")

args = parser.parse_args()

ifo = args.ifo

def main():
    # Read config
    with open("./omicron_config.yaml", "r") as file:
        omicron_config = yaml.safe_load(file)

    sample_rate = omicron_config['sample_rate']
    start = omicron_config[ifo]['start']
    end = omicron_config[ifo]['end']
    data_cache = omicron_config['data_cache']
    working_dir = omicron_config['working_dir']

    # Fetch open data
    if not os.path.exists(data_cache):
        os.mkdir(data_cache)

    # fetch_data(
    #     ifo=ifo,
    #     start=start,
    #     end=end,
    #     sample_rate=sample_rate,
    #     format="gwf",
    #     data_cache=data_cache,
    # )

    # Generate frames.lcf
    gwfs = glob.glob(f"{data_cache}/{ifo}/*.gwf")
    gwfs = sorted(gwfs)
    with open(f"{data_cache}/frames.lcf", 'w') as file:
        for gwf in gwfs:
            st = gwf.split('-')[-2]
            du = gwf.split('-')[-1].split('.')[0]
            channel = list({omicron_config[ifo]['channel']})[0]
            ch = channel.replace(":", "_")
            ch = ch.replace("-", "_")
            file.writelines(f"{ifo[0]} {ch} {st} {du} {gwf}\n")

    # Generate parameters.txt
    if not os.path.exists(working_dir):
        os.mkdir(working_dir)
    
    omicron_parameters = f"""# Omicron parameter file\n
PARAMETER   CLUSTERING       {omicron_config['parameter']['clustering']}
PARAMETER   FFTPLAN          {omicron_config['parameter']['fftplan']}
PARAMETER   TRIGGERRATEMAX   {omicron_config['parameter']['triggerratemax']}
PARAMETER   QRANGE           {omicron_config['parameter']['qrange'][0]} {omicron_config['parameter']['qrange'][1]}
PARAMETER   FREQUENCYRANGE   {omicron_config['parameter']['frequencyrange'][0]} {omicron_config['parameter']['frequencyrange'][1]}
PARAMETER   CLUSTERDT        {omicron_config['parameter']['clusterdt']}
PARAMETER   MISMATCHMAX      {omicron_config['parameter']['mismatchmax']}
PARAMETER   SNRTHRESHOLD     {omicron_config['parameter']['snrthreshold']} 
PARAMETER   PSDLENGTH        {omicron_config['parameter']['psdlength']}
PARAMETER   TIMING           {omicron_config['parameter']['timing'][0]} {omicron_config['parameter']['timing'][1]}\n
OUTPUT      DIRECTORY        {omicron_config['output']['directory']}
OUTPUT      PRODUCTS         {omicron_config['output']['products']}
OUTPUT      VERBOSITY        {omicron_config['output']['verbosity']}
OUTPUT      FORMAT           {omicron_config['output']['format']}
OUTPUT      NTRIGGERMAX      {omicron_config['output']['ntriggermax']}\n
DATA        SAMPLEFREQUENCY  {sample_rate}
DATA        FFL              {data_cache}/frames.lcf
DATA        CHANNELS         {omicron_config[ifo]['channel']}\n
    """
    with open(f"{working_dir}/parameters.txt", 'w') as file:
        file.write(omicron_parameters)

    # Run Omicron
    os.chdir(working_dir)
    output_dir = omicron_config['output']['products']
    if not os.path.exists(output_dir):
        os.mkdir(output_dir)
    # os.system(f"omicron {start} {end} parameters.txt strict")

    # Merge trigger info into one file
    h5s = glob.glob(f"{output_dir}/{channel}/*.h5")
    h5s = sorted(h5s)
    infos = []
    for h5 in h5s:
        with h5py.File(h5, 'r') as f:
            infos.extend(f['triggers'][:])

    merge_file_name = f"{output_dir}/{ifo}-glitch_info-{start}-{end-start}.hdf5"
    data = np.stack(infos)
    with h5py.File(merge_file_name, 'w') as w:
        w.create_dataset(
            "glitch_info",
            shape=data.shape,
            dtype=data.dtype,
            data=data,
        )
    print(f"Triggers are written to {merge_file_name}.")

    # Upload to S3 bucket
    s3 = S3_session(omicron_config['s3'])
    file_name = merge_file_name
    upload_dir = omicron_config['s3']['upload_dir']
    s3.upload(
        file_name=file_name,
        upload_dir=upload_dir,
    )


if __name__ == "__main__":
    main()