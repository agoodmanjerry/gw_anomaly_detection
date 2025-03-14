#!/bin/python
import os
import glob
import yaml
import argparse
from gw_anomaly_detection.data.fetch_data import fetch_data

parser = argparse.ArgumentParser()

parser.add_argument('--ifo', type=str, help="The GW detector to run omicron.")

args = parser.parse_args()

ifo = args.ifo

def main():
    # Read config
    with open("./omicron_config.yaml", "r") as file:
        omicron_config = yaml.safe_load(file)

    sample_rate = omicron_config['sample_rate']
    frame_format = omicron_config['frame_format']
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
    #     format=frame_format,
    #     data_cache=data_cache,
    # )

    # Generate frames.lcf
    gwfs = glob.glob(f"{data_cache}/{ifo}/*.gwf")
    gwfs = sorted(gwfs)
    with open(f"{data_cache}/frames.lcf", 'w') as file:
        for gwf in gwfs:
            st = gwf.split('-')[-2]
            du = gwf.split('-')[-1].split('.')[0]
            file.writelines(f"{ifo[0]} {omicron_config[ifo]['channel']} {st} {du} {gwf}\n")

    # Generate parameters.txt
    if not os.path.exists(working_dir):
        os.mkdir(working_dir)
    
    omicron_parameters = f"""# Omicron parameter file\n
PARAMETER CLUSTERING       {omicron_config['parameter']['clustering']}
PARAMETER FFTPLAN          {omicron_config['parameter']['fftplan']}
PARAMETER TRIGGERRATEMAX   {omicron_config['parameter']['triggerratemax']}
PARAMETER QRANGE           {omicron_config['parameter']['qrange'][0]} {omicron_config['parameter']['qrange'][1]}
PARAMETER FREQUENCYRANGE   {omicron_config['parameter']['frequencyrange'][0]} {omicron_config['parameter']['frequencyrange'][1]}
PARAMETER CLUSTERDT        {omicron_config['parameter']['clusterdt']}
PARAMETER MISMATCHMAX      {omicron_config['parameter']['mismatchmax']}
PARAMETER SNRTHRESHOLD     {omicron_config['parameter']['snrthreshold']} 
PARAMETER PSDLENGTH        {omicron_config['parameter']['psdlength']}
PARAMETER TIMING           {omicron_config['parameter']['timing'][0]} {omicron_config['parameter']['timing'][1]}\n
OUTPUT    DIRECTORY        {omicron_config['output']['directory']}
OUTPUT    PRODUCTS         {omicron_config['output']['products']}
OUTPUT    VERBOSITY        {omicron_config['output']['verbosity']}
OUTPUT    FORMAT           {omicron_config['output']['format']}
OUTPUT    NTRIGGERMAX      {omicron_config['output']['ntriggermax']}\n
DATA      SAMPLEFREQUENCY  {sample_rate}
DATA      FFL              f"{data_cache}/frames.lcf"
DATA      CHANNELS         {omicron_config[ifo]['channel']}\n
    """
    with open(f"{working_dir}/parameters.txt", 'w') as file:
        file.write(omicron_parameters)

    # Run Omicron
    # os.chdir(working_dir)
    # os.mkdir(omicron_config['output']['directory'])
    # os.system(f"omicron {start} {end} parameters.txt strict")

    # Gather trigger info and upload to s3


if __name__ == "__main__":
    main()