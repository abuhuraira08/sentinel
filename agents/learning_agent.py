"""
Learning Agent

Stores previous incidents.
"""


import json
import os



DATABASE="incident_memory.json"



def learn(report):


    data=[]


    if os.path.exists(DATABASE):

        with open(DATABASE,"r") as f:

            data=json.load(f)



    data.append(report)



    with open(DATABASE,"w") as f:

        json.dump(
            data,
            f,
            indent=4
        )


    return {

        "status":
        "Knowledge updated",

        "total_cases":
        len(data)

    }