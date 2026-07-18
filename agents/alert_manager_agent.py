"""
Alert Manager Agent

Converts incident response plans into
SOC-style alerts.
"""


def create_alerts(response_plans):


    alerts = []


    for item in response_plans:


        priority = item["priority"]



        if priority == "CRITICAL":

            team = "Incident Response Team"


        else:

            team = "Monitoring Team"




        alert = {


            "alert_id":
            "ALERT-" + item["server_id"],



            "server_id":
            item["server_id"],



            "hostname":
            item["hostname"],



            "priority":
            priority,



            "assigned_team":
            team,



            "status":
            "OPEN",



            "recommended_actions":
            item["recommended_actions"]

        }



        alerts.append(alert)



    return alerts