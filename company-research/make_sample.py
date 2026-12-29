import os
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as L
wb=Workbook(); w=wb.active; w.title="Shortlist"
w["A1"]="B2B research sample: wireless vibration sensor for industrial pumps"; w["A1"].font=Font(bold=True,size=15)
w["A2"]="The product is made up. The companies and sources are real, checked on 29 December 2026. This is a sample, not client work. None of these companies was contacted."
w["A3"]="Question: who could buy or resell a sensor that warns of pump problems early? Best fit: a company that services many pump brands and does not sell its own monitoring system."
H=["Priority","Company","Region","Type","What their website shows","Why they could be relevant","Risk or open question","Who to ask for (role)","Public contact","Source"]
R=[
["High","PumpsPro (Wilo Group)","UAE","Pump service company","Services pumps of every make and size. Lists vibration analysis, laser alignment and annual maintenance agreements.","Already visits customers' pumps and could add sensors to its maintenance agreements.","Part of Wilo, so check whether the group has its own monitoring product and who decides on suppliers.","Service or operations manager","pumpspro@wilo.com","https://wilo.com/ae/en/Service/PumpsPro/"],
["High","All-Pumps","Australia","Pump supplier and repairer","Lists pump repairs, site surveys, laser alignment and vibration monitoring.","Sells and services pumps, so it could resell the sensor and use it in its own service work.","Check which vibration equipment it uses today and whether it is tied to a supplier.","Service manager or product manager","1300 255 786","https://allpumps.com.au/laser-alignment-vibration-monitoring/"],
["Medium","Hydro Middle East","UAE, Oman, India","Pump repair company","Lists pump repair, performance testing and condition monitoring.","Works on critical pumps, where early warnings matter most.","Already offers condition monitoring. It may be a competitor instead of a customer.","Reliability or service manager","sales@hydromiddleeast.com","https://hydromiddleeast.hydroinc.com/"],
["Low","Sulzer service centre","Singapore","Pump maker with service centre","Its website lists its own Sulzer Sense condition monitoring.","Large customer base, but probably only useful as a technology partner.","Sells a competing product.","Partnerships or service head","+65 6800 0000 (confirm first)","https://www.sulzer.com/en/shared/services/singapore-service-center"],
["Low","KSB Singapore","Singapore","Pump maker","KSB sells its own monitoring service, KSB Guard.","Useful for competitor research on features and claims.","Sells a competing product. I did not confirm that KSB Guard is offered in Singapore.","Not recommended for outreach","Gen_info@ksb.com","https://www.ksb.com/en-ae/supremeserv/optimisation/reliability-optimisation"],
]
E=["Event","Aquatech Amsterdam","Netherlands","Water technology trade show","9-12 March 2027, at the RAI in Amsterdam.","The exhibitor list can be filtered for independent pump service companies and distributors.","Check the exhibitor list before paying for travel.","","aquatech@rai.nl","https://www.aquatechtrade.com/amsterdam/registration"]
thin=Side(style="thin",color="D5DAE1"); b=Border(thin,thin,thin,thin); col={"High":"CDEBD6","Medium":"FCE9B8","Low":"E8EAED","Event":"D5E5FA"}
for j,h in enumerate(H,1):
    c=w.cell(5,j,h); c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="1F3A5F"); c.alignment=Alignment(vertical="center",wrap_text=True); c.border=b
for i,r in enumerate(R+[E],6):
    for j,v in enumerate(r,1):
        c=w.cell(i,j,v); c.alignment=Alignment(vertical="top",wrap_text=True); c.border=b
    w.cell(i,1).fill=PatternFill("solid",fgColor=col[r[0]]); w.cell(i,1).font=Font(bold=True)
    c=w.cell(i,10); c.hyperlink=r[9]; c.font=Font(color="1F5FBF",underline="single"); w.row_dimensions[i].height=108
for j,x in enumerate([10,23,14,20,36,36,36,22,26,38],1): w.column_dimensions[L(j)].width=x
w.freeze_panes="C6"; w.page_setup.orientation="landscape"; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr.fitToPage=True
n=wb.create_sheet("How I chose"); n.column_dimensions["A"].width=110
for t in ["1. Describe the problem the product solves, who has that problem, and who pays when it happens.","2. List the types of company that touch the problem: users, service companies, distributors and equipment makers.","3. Check each company's own website for proof. A search result alone is not enough.","4. Mark companies that already sell a similar product as competitors.","5. Give a priority with a reason, and write down what is still unknown.","6. Use a role instead of a name when no named contact is public. Nothing is guessed."]: n.append([t])
for r in n["A"]: r.alignment=Alignment(wrap_text=True,vertical="top")
wb.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),"company-research-sample.xlsx"))
print("Saved company-research-sample.xlsx")
