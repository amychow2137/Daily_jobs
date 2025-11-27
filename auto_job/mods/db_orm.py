#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from ast import In
import globalvars as gl
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey,Date,UniqueConstraint
from sqlalchemy import and_,or_,not_
from datetime import datetime,timedelta

Today_Date = datetime.now().date()
Base = declarative_base()

# Run Job Table
class RunJob(Base):
    __tablename__ = 'runjob'
    id = Column(Integer, primary_key=True)
    run_seq = Column(Integer)# DWD 101-199 DWS 201-399 DWM 401-899
    run_type = Column(String(255)) # TED Other,each 25&
    run_name = Column(String(255)) # sth_yyyymmdd
    run_latest = Column(DateTime) # latest run time
    run_valid = Column(Integer) # 1 valid 0 invalid
    batch_id = Column(String(255)) # TED Other,each 25%

class RunLog(Base):
    __tablename__ = 'runlog'
    id = Column(Integer, primary_key=True,autoincrement=True)
    run_name = Column(String(255)) # sth_yyyymmdd
    run_date = Column(DateTime)
    run_time = Column(Integer)
    run_status = Column(Integer) # 0 done 1 pending 2fail
    run_result = Column(String(255)) # some info

class SoloORM(object):
    def __init__(self,db_file):
        self.engine = create_engine(f'sqlite:///{db_file}', echo=False)
        self.Session = sessionmaker(bind=self.engine)
        self.session = self.Session()
    
    def get_runjob(self,args,test_dict={}):
        if 'test_flag' in test_dict:
            if args.batchtype:
                all_runs = self.session.query(RunJob).filter(and_(RunJob.run_valid == 1,RunJob.run_name==test_dict['test_run_name'], RunJob.batch_id==args.batchtype)).order_by(RunJob.run_seq).all()
            else:
                 all_runs = self.session.query(RunJob).filter(and_(RunJob.run_valid == 1,RunJob.run_name==test_dict['test_run_name'])).order_by(RunJob.run_seq).all()
        else:
            if args.batchtype:
                all_runs = self.session.query(RunJob).filter(and_(RunJob.run_valid == 1,not_(RunJob.run_latest == Today_Date.strftime('%Y-%m-%d')+' 00:00:00.000000'),RunJob.batch_id==args.batchtype)).order_by(RunJob.run_seq).all()
            else:
                all_runs = self.session.query(RunJob).filter(and_(RunJob.run_valid == 1,not_(RunJob.run_latest == Today_Date.strftime('%Y-%m-%d')+' 00:00:00.000000'))).order_by(RunJob.run_seq).all()
        return all_runs

    def update_runjob(self, one_record):
        new_runjob = self.session.query(RunJob).filter_by(run_name=one_record['run_name']).first()
        new_runjob.run_latest = Today_Date
        self.session.commit()
    
    def update_runlog(self, one_record):
        new_runlog = RunLog(run_name=one_record['run_name'],run_date=one_record['run_date'],run_status=one_record['run_status'],run_result=one_record['run_result'])
        self.session.add(new_runlog)
        self.session.commit()
        print(f'update runlog: {one_record}')

class DWDDesignGoodWords(Base):
    __tablename__ = 'dwd_design_goodwords'
    id = Column(Integer, primary_key=True)
    add_date = Column(DateTime)
    author = Column(String(255))
    goodwords = Column(String)
    point = Column(Integer)
    status = Column(Integer)
    comment = Column(String)
    
def init_db(db_file):
    # create a db file
    engine = create_engine(f'sqlite:///{db_file}', echo=False)
    Base.metadata.create_all(engine)

if __name__ == '__main__':
    init_db('../dbs/solo.sqlite')
    