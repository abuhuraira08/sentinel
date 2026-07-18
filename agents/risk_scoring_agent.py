"""
Risk Scoring Agent
"""


def calculate_risk(threats):


    results=[]


    for item in threats:


        score = 0



        if item["threat_level"] == "HIGH":

            score += 80


        elif item["threat_level"] == "MEDIUM":

            score += 50


        else:

            score += 20



        results.append({

            "server_id":
            item["server_id"],

            "hostname":
            item["hostname"],

            "risk_score":
            score,

            "risk_level":
            "CRITICAL" if score >=80 else "NORMAL"

        })


    return results