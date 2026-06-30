import datetime
import json
import os
import re

from bson import json_util

import pymongo

from bson import ObjectId

from flask import Flask,render_template,request,session,redirect

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = APP_ROOT + "/static"

#db connection
dbConn = pymongo.MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017/"))
my_db = dbConn["BusTicketManagement"] #db name

#db collections]
admin_col = my_db['admin']
busCompany_col = my_db["busOwner"]
bus_col = my_db["bus"]
location_col = my_db["locations"]
schedule_col = my_db["schedules"]
user_col = my_db["customers"]
booking_col = my_db["bookings"]
payment_col = my_db["payments"]
ticket_col = my_db["tickets"]

#Flask Server Creation

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

admin_count = admin_col.find_one({})

if admin_count == None:
    admin_col.insert_one({"userName": os.getenv("ADMIN_USERNAME", "admin"), "password": os.getenv("ADMIN_PASSWORD", "admin")})


#server routes and methods

@app.route("/")
def index():
    locations = location_col.find()
    locations2 = location_col.find()
    return render_template("index.html",locations=locations,locations2=locations2)



@app.route("/aLogin")
def aLogin():
    return render_template("aLogin.html")

@app.route("/bLogin")
def bLogin():
    return render_template("bLogin.html")

@app.route("/uLogin")
def uLogin():
    return render_template("uLogin.html")

@app.route("/adminLoginAction",methods=['post'])
def adminLoginAction():
    userName = request.form.get("userName")
    password = request.form.get("password")
    count = admin_col.count_documents({"userName":userName,"password":password})
    if count >0:
        session['role'] = 'admin'
        return redirect("/adminHome")
    else:
        return render_template("message.html",message="Invalid Login Details",color="text-danger")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/adminHome")
def adminHome():
    return render_template("adminHome.html")


@app.route("/locations")
def locations():
    locations = location_col.find({})
    return render_template("locations.html",locations=locations)

@app.route("/addLocationAction")
def addLocationAction():
    locationName = request.args.get("locationName")
    query = {"locationName":locationName}
    count = location_col.count_documents(query)
    if count == 0:
        location_col.insert_one(query)
        return redirect("/locations")
    else:
        return render_template("message.html",message=""+locationName+" Exists",color="text-danger")

@app.route("/busCompanyReg")
def busCompanyReg():
    return render_template("busCompanyReg.html")

@app.route("/busCompanyRegAction",methods=['post'])
def busCompanyRegAction():
    first_name = request.form.get("first_name")
    last_name  = request.form.get("last_name")
    zipCode = request.form.get("zipCode")
    state = request.form.get("state")
    city = request.form.get("city")
    companyName = request.form.get("companyName")
    password2 = request.form.get("password2")
    ssn = request.form.get("ssn")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    address = request.form.get("address")
    query = {"$or":[{"phone":phone},{"email":email}]}
    if password2 != password:
        return render_template("message.html", message="Password and Confirm Password  Not Matched", color="text-primary")
    count = busCompany_col.count_documents(query)
    if count == 0:
        busCompany_col.insert_one({"first_name":first_name,"last_name":last_name,"zipCode":zipCode,"state":state,"city":city,"companyName":companyName,"ssn":ssn,"email":email,"phone":phone,"password":password,"address":address,"status":"Not verified"})
        return render_template("message.html",message="Registered Successfully",color="text-success")
    else:
        return render_template("message.html",message="Duplicate Details",color="text-danger")


@app.route("/buOwnerLoginAction",methods=['post'])
def buOwnerLoginAction():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email":email,"password":password}
    count = busCompany_col.count_documents(query)
    if count > 0:
        busCompanyDetails = busCompany_col.find_one(query)
        if busCompanyDetails['status'] == 'Verified':
            session['role'] = "busCompany"
            session['busCompanyId'] = str(busCompanyDetails['_id'])
            return redirect("/busCompanyHome")
        return render_template("message.html", message="You Can Login After Admin Verification", color="text-warning")
    else:
        return render_template("message.html",message="Invalid Login Details",color="text-danger")

@app.route("/busCompanyHome")
def busCompanyHome():
    busCompany = busCompany_col.find_one({"_id":ObjectId(session['busCompanyId'])})
    return render_template("busCompanyHome.html",busCompany=busCompany)


@app.route("/busOwners")
def busOwners():
    busCompanies = busCompany_col.find()
    return render_template("busCompanies.html",busCompanies=busCompanies)


@app.route("/busCompanyStatus")
def busCompanyStatus():
    busCompanyId = request.args.get("busCompanyId")
    busCompany = busCompany_col.find_one({"_id":ObjectId(busCompanyId)})
    if busCompany['status'] == 'Not verified':
        busCompany_col.update_one({"_id":ObjectId(busCompanyId)},{"$set":{"status":"Verified"}})
    else:
        busCompany_col.update_one({"_id": ObjectId(busCompanyId)}, {"$set":{"status": "Not verified"}})
    return busOwners()

@app.route("/buses")
def buses():
    buses = bus_col.find({"busCompanyId":ObjectId(session['busCompanyId'])})
    print(buses)
    return render_template("buses.html",locations=locations,buses=buses,getBusCompanyById=getBusCompanyById)


@app.route("/addBusAction",methods=['post'])
def addBusAction():
    title = request.form.get("title")
    busNumber = request.form.get("busNumber")
    capacity = request.form.get("capacity")
    picture = request.files.get("picture")
    about = request.form.get("about")
    busType = request.form.get('busType')
    path = APP_ROOT + "/bus/" + picture.filename
    picture.save(path)
    query = {"busNumber":busNumber}
    count = bus_col.count_documents(query)
    if count == 0:
        bus_col.insert_one({"title":title,"busNumber":busNumber,"capacity":capacity,"picture":picture.filename,"about":about,"status":"available","busCompanyId":ObjectId(session['busCompanyId']),"busType":busType})
        return redirect("/buses")
    else:
        return render_template("message.html",message="Duplicate Bus",color="text-danger")

def getBusCompanyById(busCompanyId):
    busCompany = busCompany_col.find_one({"_id":ObjectId(busCompanyId)})
    return busCompany


@app.route("/addSchedule",methods=['post'])
def addSchedule():
    busId = request.form.get("busId")
    locations = location_col.find()
    locations2 = location_col.find()
    return render_template("addSchedule.html",locations=locations,busId=busId,locations2=locations2,str=str)

@app.route("/get_locations")
def get_locations():
    locations3 = location_col.find()

    return json.loads(json_util.dumps(locations3))

@app.route("/addScheduleAction",methods=['post'])
def addScheduleAction():
    busId = request.form.get("busId")
    SourcePlatform = request.form.get("SourcePlatform")
    DestinationPlatform = request.form.get("DestinationPlatform")
    start_location_id = request.form.get("start_location_id")
    end_location_id = request.form.get("end_location_id")
    if start_location_id == end_location_id or end_location_id ==start_location_id:
        return render_template("message.html",message="From and To Location Should Not Be Same",color="text-primary")
    departureTime = request.form.get("departureTime")
    arrivalTime = request.form.get("arrivalTime")
    numberOfStations = request.form.get("numberOfStations")
    datestring = str(arrivalTime)
    datestring2 = str(departureTime)
    arrivalTime = datestring.replace("T"," ")
    departureTime = datestring2.replace("T"," ")
    departureTime = datetime.datetime.strptime(departureTime, "%Y-%m-%d %H:%M")
    departurDate = departureTime.replace(hour=0, minute=0, second=0)
    departurDate = str(departurDate)
    departurDate = departurDate.split(" ",)[0]
    arrivalTime = datetime.datetime.strptime(arrivalTime, "%Y-%m-%d %H:%M")
    ticketPrice = request.form.get("ticketPrice")
    busScheudles = schedule_col.find({"busId":ObjectId(busId)})
    print(type(departureTime))
    busScheudleIds = []
    for busScheudle in busScheudles:
        busScheudleIds.append(busScheudle['_id'])
    query = {"$or": [
        {"departureTime": {"$gte": departureTime, "$lte": arrivalTime}, "arrivalTime": {"$gte": departureTime, "$gte": arrivalTime}, "_id": {"$in": busScheudleIds}},
        {"departureTime": {"$lte": departureTime, "$lte": arrivalTime},"arrivalTime": {"$lte": departureTime, "$gte": arrivalTime}, "_id": {"$in": busScheudleIds}},
        {"departureTime": {"$lte": departureTime, "$lte": arrivalTime},"end_date": {"$gte": departureTime, "$gte": arrivalTime}, "_id": {"$in": busScheudleIds}},
        {"departureTime": {"$gte": departureTime, "$lte": arrivalTime},"end_date": {"$gte": departureTime, "$lte": arrivalTime}, "_id": {"$in": busScheudleIds}}
        ]}
    print(query)
    count = schedule_col.count_documents(query)
    print(count)
    if count>0:
        return render_template("message.html",message="Time Conflict On These dateTimes",color="text-danger")
    schedule_col.insert_one({"start_location_id":ObjectId(start_location_id),"end_location_id":ObjectId(end_location_id),"departureTime":departureTime,"arrivalTime":arrivalTime,"busId":ObjectId(busId),"ticketPrice":ticketPrice,"departurDate":departurDate,"SourcePlatform":SourcePlatform,"DestinationPlatform":DestinationPlatform,"numberOfStations":numberOfStations})
    return render_template("message.html",message="Schedule Added",color="text-success")

@app.route("/busSchedules",methods=['post'])
def busSchedules():
    busId = request.form.get("busId")
    schedules = schedule_col.find({"busId":ObjectId(busId)})
    return render_template("busSchedules.html",get_seats_available=get_seats_available,schedules=schedules,getBusbyId=getBusbyId,getStartLocation_by_id=getStartLocation_by_id,getEndLocation_by_id=getEndLocation_by_id,getStationById=getStationById)

def getBusbyId(busId):
    bus = bus_col.find_one({"_id":ObjectId(busId)})
    return bus

def getStartLocation_by_id(start_location_id):
    location = location_col.find_one({"_id":ObjectId(start_location_id)})
    return location

def getEndLocation_by_id(end_location_id):
    location = location_col.find_one({"_id":ObjectId(end_location_id)})
    return location

def getStationById(stationId):
    locations = location_col.find_one({'_id':ObjectId(stationId)})
    print(locations)
    return locations


@app.route("/customerLoginAction",methods=['post'])
def customerLoginAction():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email":email,"password":password}
    count = user_col.count_documents(query)
    if count >0:
        user = user_col.find_one(query)
        session['role'] = "user"
        session['userId'] = str(user['_id'])
        return redirect("/userHome")
    else:
       return render_template("message.html",message="Invalid Login Details",color="text-danger")


@app.route("/cReg")
def cReg():
    return render_template("userReg.html")

@app.route("/customerRegAction",methods=['post'])
def customerRegAction():
    name = request.form.get("name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    password = request.form.get("password")
    age = request.form.get("age")
    address = request.form.get("address")
    query = {"$or":[{"email":email},{"phone":phone}]}
    count = user_col.count_documents(query)
    if count == 0:
        user_col.insert_one({"name":name,"phone":phone,"email":email,"password":password,"age":age,"address":address})
        return render_template("message.html",message="Customer Added Successfully",color="text-success")
    else:
        return render_template("message.html", message="Duplicate Details", color="text-danger")

@app.route("/userHome")
def userHome():
    locations = location_col.find()
    locations2 = location_col.find()
    return render_template("userHome.html",locations2=locations2,locations=locations)

@app.route("/bookTickets")
def bookTickets():
    return render_template("bookTickets.html")

@app.route("/bookTickets1",methods=['post'])
def bookTickets1():
    source_location_id = request.form.get("source_location_id")
    destination_location_id = request.form.get('destination_location_id')
    date = request.form.get("date")
    query = {"departurDate":date}
    schedule_buses = schedule_col.find(query)
    return render_template("bookTickets1.html",get_seats_available=get_seats_available,getStationById=getStationById,getStartLocation_by_id=getStartLocation_by_id,getEndLocation_by_id=getEndLocation_by_id,get_bus_by_bus_id=get_bus_by_bus_id,get_destination_by_location_id=get_destination_by_location_id,get_source_by_location_id=get_source_by_location_id,schedule_buses=schedule_buses,source_location_id=source_location_id,destination_location_id=destination_location_id,date=date)


def get_source_by_location_id(source_location_id):
    location = location_col.find_one({"_id":ObjectId(source_location_id)})
    return location


def get_destination_by_location_id(destination_location_id):
    location = location_col.find_one({"_id": ObjectId(destination_location_id)})
    return location

def get_bus_by_bus_id(busId):
    bus = bus_col.find_one({"_id":ObjectId(busId)})
    return bus

@app.route("/book_seats")
def book_seats():
    schedule_id = request.args.get("schedule_id")
    source_location_id = request.args.get("source_location_id")
    destination_location_id = request.args.get("destination_location_id")
    date = request.args.get("date")
    query = {"_id":ObjectId(schedule_id)}
    schedule_buses = schedule_col.find_one(query)
    return render_template("book_seats.html",is_seat_booked=is_seat_booked,int=int,getStartLocation_by_id=getStartLocation_by_id,getEndLocation_by_id=getEndLocation_by_id,get_bus_by_bus_id=get_bus_by_bus_id,schedule_buses=schedule_buses,source_location_id=source_location_id,schedule_id=schedule_id,destination_location_id=destination_location_id,date=date)


@app.route("/book_seats1",methods=['post'])
def book_seats1():
    source_location_id = request.form.get("source_location_id")
    destination_location_id = request.form.get("destination_location_id")
    schedule_id = request.form.get("schedule_id")
    date = request.form.get("date")
    number_of_seats = request.form.get("number_of_seats")
    price = request.form.get("price")
    schedule = schedule_col.find_one({"_id":ObjectId(schedule_id)})
    bus = bus_col.find_one({"_id":ObjectId(schedule['busId'])})
    totalPrice = float(number_of_seats)*float(price)

    seatNumbers = []
    booking = booking_col.insert_one({"totalPrice":totalPrice,"bookedDate":date,"schedule_id":ObjectId(schedule_id),"userId":ObjectId(session['userId']),"number_of_seats":number_of_seats,"status":"Payment Pending"})
    bookingId = booking.inserted_id
    for i in range(1, int(bus['capacity']) + 1):
        seat_number = request.form.get("seat" + str(i))
        seatNumbers.append(seat_number)
        if seat_number != None:
            name = request.form.get("name" + str(i))
            age = request.form.get("age" + str(i))
            gender = request.form.get("gender" + str(i))
            ticket_col.insert_one({"name":name,"gender":gender,"age":age,"status":"Payment Pending","bookingId":ObjectId(bookingId),"seat_number":i})
    return render_template("book_seats1.html",bookingId=bookingId,totalPrice=totalPrice,date=date)

@app.route("/book_seats2",methods=['post'])
def book_seats2():
    bookingId = request.form.get("bookingId")
    holder_name = request.form.get("holder_name")
    card_number = request.form.get("card_number")
    expire_date = request.form.get("expire_date")
    amount = request.form.get("amount")
    date = request.form.get("date")
    query = {"$set":{"status":"Tickets Booked"}}
    booking = booking_col.update_one({"_id":ObjectId(bookingId)},query)
    payment_col.insert_one({'holder_name':holder_name,"card_number":card_number,"expire_date":expire_date,"amount":amount,"date":date,"status":"Amount Paid","bookingId":ObjectId(bookingId)})
    tickets = ticket_col.find({"bookingId":ObjectId(bookingId)})
    for ticket in tickets:
        query2 = {"$set":{"status":"Tickets Booked"}}
        ticket_col.update_one({"_id":ObjectId(ticket['_id'])},query2)
    return render_template("message.html",message="Tickets Booked",color="text-success")

@app.route("/bookings")
def bookings():
    query = {}
    if session['role'] == 'user':
        query = {"userId":ObjectId(session['userId'])}
    elif session['role'] == 'busCompany':
        scheduleId = request.args.get("scheduleId")
        query = {"schedule_id":ObjectId(scheduleId)}
    bookings = booking_col.find(query)
    return render_template("bookings.html",get_user_by_id=get_user_by_id,get_ticket_by_booking_id=get_ticket_by_booking_id,get_destination_location_by_id=get_destination_location_by_id,bookings=bookings,get_schedule_by_booking_id=get_schedule_by_booking_id,get_bus_by_schedule_id=get_bus_by_schedule_id,get_source_location_by_id=get_source_location_by_id)

def get_schedule_by_booking_id(schedule_id):
    schedule = schedule_col.find_one({"_id":ObjectId(schedule_id)})
    return schedule

def get_bus_by_schedule_id(busId):
    bus = bus_col.find_one({"_id":ObjectId(busId)})
    return bus

def get_source_location_by_id(start_location_id):
    start_location = location_col.find_one({"_id":ObjectId(start_location_id)})
    return start_location

def get_destination_location_by_id(end_location_id):
    end_location = location_col.find_one({"_id": ObjectId(end_location_id)})
    return end_location

def get_ticket_by_booking_id(bookingId):
    tickets = ticket_col.find({"bookingId":ObjectId(bookingId)})
    return tickets

def get_user_by_id(userId):
    user = user_col.find_one({"_id":ObjectId(userId)})
    return user

@app.route("/view_payment")
def view_payment():
    bookingId = request.args.get("booking_id")
    payment = payment_col.find_one({"bookingId":ObjectId(bookingId)})
    return render_template("view_payment.html",payment=payment,get_user_by_payment=get_user_by_payment)

def get_user_by_payment(bookingId):
    booking = booking_col.find_one({"_id":ObjectId(bookingId)})
    user = user_col.find_one({"_id":ObjectId(booking['userId'])})
    return user

def is_seat_booked(schedule_id,seat):
    query = {"schedule_id":ObjectId(schedule_id),"status":"Tickets Booked"}
    booking = booking_col.find_one(query)
    if booking!=None:
        tickets = ticket_col.find({'bookingId':ObjectId(booking['_id'])})
        for ticket in tickets:
            if int(ticket['seat_number']) == int(seat):
                return True

    return False

@app.route("/cancelBooking")
def cancelBooking():
    bookingId = request.args.get("bookingId")
    query = {"$set":{"status":"Cancelled"}}
    booking_col.update_one({"_id":ObjectId(bookingId)},query)
    booking = booking_col.find_one({"_id": ObjectId(bookingId)})
    tickets = ticket_col.find({'bookingId':ObjectId(bookingId)})
    for ticket in tickets:
        query2 = {"$set":{"status":"Cancelled"}}
        ticket_col.update_one({"_id":ObjectId(ticket['_id'])},query2)
    return render_template("message.html",message="Booking Cancelled",color="text-danger")

@app.route("/users")
def users():
    users = user_col.find()
    return render_template("users.html",users=users)

@app.route("/busBookings")
def busBookings():
    query = {"busCompanyId":ObjectId(session['busCompanyId'])}
    buses = bus_col.find(query)
    busIds = []
    for bus in buses:
        busId = bus['_id']
        busIds.append(ObjectId(busId))
    schedule_ids = []
    for busId in busIds:
        schedules = schedule_col.find({"busId":ObjectId(busId)})
        for schedule in schedules:
            schedule_ids.append(ObjectId(schedule['_id']))
    bookings = []
    for schedule_id in schedule_ids:
        booking = booking_col.find({"schedule_id":ObjectId(schedule_id)})
        bookings.append(booking)
    bookings = list(bookings)
    return render_template("busBookings.html",bookings=bookings,get_user_by_id=get_user_by_id,get_ticket_by_booking_id=get_ticket_by_booking_id,get_schedule_by_booking_id=get_schedule_by_booking_id,get_bus_by_schedule_id=get_bus_by_schedule_id,get_destination_location_by_id=get_destination_location_by_id,get_source_location_by_id=get_source_location_by_id)


def get_seats_available(schedule_id,capacity):
    query = {"schedule_id":ObjectId(schedule_id),"status":'Tickets Booked'}
    bookings = booking_col.find(query)
    seats_booked = 0
    for booking in bookings:
        query2 = {"bookingId":ObjectId(booking['_id'])}
        tickets = ticket_col.find(query2)
        tickets = list(tickets)
        seats_booked = seats_booked + len(tickets)
    available_seats = int(capacity)-seats_booked
    return available_seats


@app.route("/editLocation")
def editLocation():
    location_id = request.args.get("location_id")
    location = location_col.find_one({"_id":ObjectId(location_id)})
    return render_template("editLocation.html",location=location,location_id=location_id)


@app.route("/editLocationAction",methods=['post'])
def editLocationAction():
    location_id = request.form.get("location_id")
    locationName = request.form.get("locationName")
    query = {"$set":{"locationName":locationName}}
    location_col.update_one({"_id":ObjectId(location_id)},query)
    return redirect("/locations")

app.run(debug=True)














