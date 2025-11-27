import datetime as dt
from dateutil.relativedelta import relativedelta

# shared variables
shared_dict = {}
shared_dict['PRTDAILY_URL'] = ''
shared_dict['RPTSTATUS_URL'] = ''

# project dir
from pathlib import Path
current_directory = Path(__file__).resolve().parent
ROOTDIR = str(current_directory.parent)

# date s
TODAY8DATE = dt.datetime.now().strftime('%Y%m%d')
TODAY10DATE = dt.datetime.now().strftime('%Y-%m-%d')
YES8DATE = (dt.datetime.now() - dt.timedelta(days=1)).strftime('%Y%m%d')
YES10DATE = (dt.datetime.now() - dt.timedelta(days=1)).strftime('%Y-%m-%d')
AGO8DATE_7 = (dt.datetime.now() - dt.timedelta(days=7)).strftime('%Y%m%d')
AGO8DATE_30 = (dt.datetime.now() - dt.timedelta(days=30)).strftime('%Y%m%d')
WEEKDAY = dt.datetime.now().weekday()
MONTHDAY = dt.datetime.now().day
YEARDAY = dt.datetime.now().timetuple().tm_yday
YEAR8DATE = dt.datetime.now().strftime('%Y0101')
THIS10MONTH = dt.datetime.now().strftime('%Y-%m-01')
THIS10WEEK = (dt.datetime.now().date() - dt.timedelta(days=WEEKDAY)).strftime('%Y-%m-%d')
FRI10WEEK = (dt.datetime.strptime(THIS10WEEK, '%Y-%m-%d') + dt.timedelta(days=5)).strftime('%Y-%m-%d')
TWONEXT10MONTH = (dt.datetime.now() + relativedelta(months=2)).strftime('%Y-%m-01')

# testmode
TESTMODE = False

# public func
def workday_diff(day1,day2):
    """
    calculate the workday diff between two days
    """
    date1 = dt.datetime.strptime(day1, '%Y-%m-%d').date()
    date2 = dt.datetime.strptime(day2, '%Y-%m-%d').date()
    delta = date2 - date1
    workdays = 0
    for i in range(delta.days + 1):
        currwnt_date = date1 + dt.timedelta(days=i)
        if currwnt_date.weekday() < 5:
            workdays += 1
    return workdays

if __name__ == '__main__':
    print(ROOTDIR)
    print(workday_diff('2023-08-01','2023-08-10'))
