"""
Threat Intelligence Agent
"""


def analyze_threats(anomalies):

    results = []


    for item in anomalies:


        threat_level = "LOW"

        indicators = []



        for reason in item["reasons"]:


            if "CRITICAL" in reason:

                threat_level = "HIGH"

                indicators.append(
                    "Critical system indicator"
                )


            if "ERROR" in reason:

                indicators.append(
                    "Application failure indicator"
                )



            if "CPU" in reason:

                indicators.append(
                    "Possible resource abuse"
                )



        results.append({

            "server_id":
            item["server_id"],

            "hostname":
            item["hostname"],

            "threat_level":
            threat_level,

            "indicators":
            indicators

        })


    return results