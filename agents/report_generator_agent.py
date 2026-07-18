"""
SOC Report Generator
"""


def generate_report(alerts,risk):


    return {


        "report":

        "Sentinel SOC Automated Incident Report",


        "total_alerts":

        len(alerts),


        "critical_systems":

        [

            x["hostname"]

            for x in risk

            if x["risk_level"]=="CRITICAL"

        ],


        "alerts":

        alerts


    }