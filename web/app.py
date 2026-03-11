from flask import Flask, jsonify, request
from flask_restful import Api, Resource
import bcrypt
from pymongo import MongoClient

# initialisatin

app = Flask(__name__)
api = Api(app)

client = MongoClient("mongodb://db:27017")
db = client.bank

user = db['users']

# bunch of helper functions

def Exist(username):
    if user.count_documents({"Username": username}) == 0:
        return False
    else:
        return True


def CorrectCredentials(username, password):

    if not Exist(username):
        return generate_json(301, 'Username is not correct!!'), True

    stored_hash = user.find_one({"Username": username})["Password"]

    if not bcrypt.checkpw(password.encode("utf8"), stored_hash):
        return generate_json(302, "Incorrect Password"), True

    return None, False


def generate_json(status_code, message):
    retjson = {
        "Status_code": status_code,
        "Message": message
    }
    return retjson


def cashwithUser(username):
    data = user.find_one({"Username": username})
    return data["Own"]


def debtofUser(username):
    data = user.find_one({"Username": username})
    return data["Debt"]


def updateAccount(username, balance):
    user.update_one({
        "Username": username
    }, {
        '$set': {
            "Own": balance
        }
    })


def updateDebt(username, balance):
    user.update_one({
        "Username": username
    }, {
        '$set': {
            "Debt": balance
        }
    })


# api routes classes

class Register(Resource):
    def post(self):

        posted_data = request.get_json()

        username = posted_data["Username"]
        password = posted_data["Password"]

        if Exist(username):
            retjson = {
                "Status_code": 301,
                "Message": "Invalid username.Username already exist"
            }
            return jsonify(retjson)

        hashpw = bcrypt.hashpw(password.encode('utf8'), bcrypt.gensalt())

        user.insert_one({
            "Username": username,
            "Password": hashpw,
            "Own": 0,
            "Debt": 0
        })

        retjson = {
            "Status_code": 200,
            "Message": "You've successfully registered for the API"
        }

        return jsonify(retjson)


class Add(Resource):
    def post(self):

        postedData = request.get_json()

        username = postedData["username"]
        password = postedData["password"]
        money = postedData["amount"]

        retJson, error = CorrectCredentials(username, password)
        if error:
            return jsonify(retJson)

        if money <= 0:
            return jsonify(generate_json(304, "The money amount entered must be greater than 0"))

        cash = cashwithUser(username)

        money -= 0.1  # Transaction fee

        bank_cash = cashwithUser("BANK")
        updateAccount("BANK", bank_cash + 0.1)

        updateAccount(username, cash + money)

        return jsonify(generate_json(200, "Amount Added Successfully to account"))


class Transfer(Resource):
    def post(self):

        posted_data = request.get_json()

        username = posted_data["Username"]
        password = posted_data["Password"]
        to = posted_data["To"]
        money = posted_data["Amount"]

        retjson, error = CorrectCredentials(username, password)
        if error:
            return jsonify(retjson)

        if not Exist(to):
            return jsonify(generate_json(305, "Receiver does not exist"))

        cash = cashwithUser(username)

        if cash <= 0:
            return jsonify(generate_json(303, 'You are out of cash.Please add money to the account'))

        if cash < money:
            return jsonify(generate_json(304, 'not enough money in the account!!'))

        if money <= 0:
            return jsonify(generate_json(304, 'Please enter a valid amount to send!!'))

        cash_from = cashwithUser(username)
        cash_to = cashwithUser(to)
        bank_cash = cashwithUser("BANK")

        updateAccount("BANK", bank_cash + 0.1)
        updateAccount(username, cash_from - money)
        updateAccount(to, cash_to + money - 0.1)

        return jsonify(generate_json(200, "Amount added successfully to account"))


class Balance(Resource):
    def post(self):

        posted_data = request.get_json()

        username = posted_data["Username"]
        password = posted_data["Password"]

        retjson, error = CorrectCredentials(username, password)
        if error:
            return jsonify(retjson)

        retjson = user.find_one({
            "Username": username
        }, {
            "_id": 0,
            "Password": 0
        })

        return jsonify(retjson)


class TakeLoan(Resource):
    def post(self):

        posted_data = request.get_json()

        username = posted_data["Username"]
        password = posted_data["Password"]
        Loan = posted_data["LoanAmount"]

        retjson, error = CorrectCredentials(username, password)
        if error:
            return jsonify(retjson)

        cashuser = cashwithUser(username)
        debtuser = debtofUser(username)

        updateAccount(username, cashuser + Loan)
        updateDebt(username, debtuser + Loan)

        return jsonify(generate_json(200, "Loan added successfully to account"))


class PayLoan(Resource):
    def post(self):

        posted_data = request.get_json()

        username = posted_data["Username"]
        password = posted_data["Password"]
        money = posted_data["LoanMoney"]

        retjson, error = CorrectCredentials(username, password)
        if error:
            return jsonify(retjson)

        debtuser = debtofUser(username)
        cash = cashwithUser(username)

        if cash < money:
            return jsonify(generate_json(303, 'Not enough cash to Repay loan!!!'))

        if money > debtuser:
            return jsonify(generate_json(304, 'Repayment exceeds debt amount'))

        updateAccount(username, cash - money)
        updateDebt(username, debtuser - money)

        remaining_loan = debtofUser(username)

        return jsonify(generate_json(200, f"Loan repayed successfully to Bank remaing loan {remaining_loan}"))


api.add_resource(Register, '/register')
api.add_resource(Add, '/add')
api.add_resource(Transfer, '/transfer')
api.add_resource(Balance, '/balance')
api.add_resource(TakeLoan, '/takeloan')
api.add_resource(PayLoan, '/payloan')


if __name__ == "__main__":
    app.run(host='0.0.0.0')