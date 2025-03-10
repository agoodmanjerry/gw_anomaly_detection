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

    sample_rate = omicron_config['omicron']['sample_rate']
    frame_format = omicron_config['omicron']['frame_format']
    start = omicron_config['omicron'][ifo]['start']
    end = omicron_config['omicron'][ifo]['end']
    data_cache = omicron_config['omicron']['data_cache']
    working_dir = omicron_config['omicron']['working_dir']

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
    # gwfs = glob.glob(f"{data_cache}/{ifo}/*.gwf")
    # gwfs = sorted(gwfs)
    # with open(f"{data_cache}/frames.lcf", 'w') as file:
    #     for gwf in gwfs:
    #         file.writelines(f"{gwf}\n")

    # Generate parameters.txt
    if not os.path.exists(working_dir):
        os.mkdir(working_dir)
    
    omicron_parameters = f"""# Omicron parameter file\n
PARAMETER CLUSTERING {omicron_config['parameter']['clustering']}
PARAMETER FFTPLAN {omicron_config['parameter']['fftplan']}
PARAMETER TRIGGERRATEMAX {omicron_config['parameter']['triggerratemax']}
PARAMETER QRANGE {omicron_config['parameter']['qrange']}
PARAMETER FREQUENCYRANGE {omicron_config['parameter']['frequencyrange']}
PARAMETER CLUSTERDT {omicron_config['parameter']['clusterdt']}
PARAMETER MISMATCHMAX {omicron_config['parameter']['mismatchmax']}
PARAMETER SNRTHRESHOLD{omicron_config['parameter']['snrthreshold']} 
PARAMETER PSDLENGTH {omicron_config['parameter']['psdlength']}
PARAMETER TIMING {omicron_config['parameter']['timing']}\n
OUTPUT    DIRECTORY
OUTPUT    PRODUCTS triggers
OUTPUT    VERBOSITY 1
OUTPUT    FORMAT 
OUTPUT    NTRIGGERMAX \n
DATA      SAMPLEFREQUENCY
DATA      FFL
DATA      CHANNELS \n
    """
    print(omicron_parameters)

    # Run Omicron

    # Gather trigger info and upload to s3


if __name__ == "__main__":
    main()