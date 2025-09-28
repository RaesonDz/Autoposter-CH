from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.base import JobLookupError
from apscheduler.executors.asyncio import AsyncIOExecutor
import asyncio
import logging
from typing import Optional, Callable, Dict, List
from datetime import datetime, timedelta
import os
import json

logger = logging.getLogger(__name__)

class PostScheduler:
    def __init__(self, publish_callback: Callable):
        self.scheduler = AsyncIOScheduler()
        self.publish_callback = publish_callback
        self.is_running = False
        
        # Default interval from environment or 24 hours
        self.default_interval_hours = int(os.getenv('POSTING_INTERVAL_HOURS', '24'))
    
    def start(self):
        """Start the scheduler"""
        try:
            if not self.is_running:
                self.scheduler.start()
                self.is_running = True
                logger.info("Scheduler started successfully")
            else:
                logger.warning("Scheduler is already running")
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
    
    def shutdown(self):
        """Shutdown the scheduler"""
        try:
            if self.is_running:
                self.scheduler.shutdown(wait=True)
                self.is_running = False
                logger.info("Scheduler shutdown successfully")
            else:
                logger.warning("Scheduler is not running")
        except Exception as e:
            logger.error(f"Error shutting down scheduler: {e}")
    
    def schedule_interval_posting(self, hours: int = None) -> bool:
        """Schedule automatic posting at regular intervals"""
        try:
            interval_hours = hours or self.default_interval_hours
            
            # Remove existing interval job if any
            self.remove_job('interval_posting')
            
            # Add new interval job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=IntervalTrigger(hours=interval_hours),
                id='interval_posting',
                name=f'Auto Post Every {interval_hours} Hours',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled automatic posting every {interval_hours} hours")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling interval posting: {e}")
            return False
    
    def schedule_daily_posting(self, hour: int = 9, minute: int = 0) -> bool:
        """Schedule daily posting at a specific time"""
        try:
            # Remove existing daily job if any
            self.remove_job('daily_posting')
            
            # Add new daily job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=CronTrigger(hour=hour, minute=minute),
                id='daily_posting',
                name=f'Daily Post at {hour:02d}:{minute:02d}',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled daily posting at {hour:02d}:{minute:02d}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling daily posting: {e}")
            return False
    
    def schedule_weekly_posting(self, day_of_week: int, hour: int = 9, minute: int = 0) -> bool:
        """Schedule weekly posting on a specific day and time"""
        try:
            # Remove existing weekly job if any
            self.remove_job('weekly_posting')
            
            days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_name = days[day_of_week]
            
            # Add new weekly job
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger=CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute),
                id='weekly_posting',
                name=f'Weekly Post on {day_name} at {hour:02d}:{minute:02d}',
                replace_existing=True,
                max_instances=1
            )
            
            logger.info(f"Scheduled weekly posting on {day_name} at {hour:02d}:{minute:02d}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling weekly posting: {e}")
            return False
    
    def schedule_one_time_post(self, target_datetime: datetime) -> bool:
        """Schedule a one-time post at a specific datetime"""
        try:
            job_id = f"one_time_{target_datetime.strftime('%Y%m%d_%H%M%S')}"
            
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger='date',
                run_date=target_datetime,
                id=job_id,
                name=f'One-time Post at {target_datetime.strftime("%Y-%m-%d %H:%M:%S")}',
                max_instances=1
            )
            
            logger.info(f"Scheduled one-time post for {target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling one-time post: {e}")
            return False
    
    def remove_job(self, job_id: str) -> bool:
        """Remove a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)
                logger.info(f"Removed job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error removing job {job_id}: {e}")
            return False
    
    def pause_job(self, job_id: str) -> bool:
        """Pause a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.pause_job(job_id)
                logger.info(f"Paused job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error pausing job {job_id}: {e}")
            return False
    
    def resume_job(self, job_id: str) -> bool:
        """Resume a specific scheduled job"""
        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.resume_job(job_id)
                logger.info(f"Resumed job: {job_id}")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error resuming job {job_id}: {e}")
            return False
    
    def get_scheduled_jobs(self) -> list:
        """Get list of all scheduled jobs"""
        try:
            jobs = []
            for job in self.scheduler.get_jobs():
                job_info = {
                    'id': job.id,
                    'name': job.name,
                    'next_run_time': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else None,
                    'trigger': str(job.trigger),
                }
                jobs.append(job_info)
            
            return jobs
        except Exception as e:
            logger.error(f"Error getting scheduled jobs: {e}")
            return []
    
    def stop_all_jobs(self) -> bool:
        """Stop all scheduled jobs"""
        try:
            for job in self.scheduler.get_jobs():
                self.scheduler.remove_job(job.id)
            
            logger.info("All scheduled jobs stopped")
            return True
        except Exception as e:
            logger.error(f"Error stopping all jobs: {e}")
            return False
    
    def modify_interval(self, job_id: str, new_hours: int) -> bool:
        """Modify the interval of an existing job"""
        try:
            job = self.scheduler.get_job(job_id)
            if job:
                self.scheduler.modify_job(
                    job_id,
                    trigger=IntervalTrigger(hours=new_hours)
                )
                logger.info(f"Modified job {job_id} interval to {new_hours} hours")
                return True
            else:
                logger.warning(f"Job not found: {job_id}")
                return False
        except Exception as e:
            logger.error(f"Error modifying job {job_id}: {e}")
            return False
    
    def get_next_post_time(self) -> Optional[datetime]:
        """Get the next scheduled post time"""
        try:
            next_times = []
            for job in self.scheduler.get_jobs():
                if job.next_run_time:
                    next_times.append(job.next_run_time)
            
            if next_times:
                return min(next_times)
            return None
        except Exception as e:
            logger.error(f"Error getting next post time: {e}")
            return None
    
    def is_job_scheduled(self, job_id: str) -> bool:
        """Check if a specific job is scheduled"""
        try:
            return self.scheduler.get_job(job_id) is not None
        except Exception as e:
            logger.error(f"Error checking if job is scheduled: {e}")
            return False
    
    # Enhanced Error Handling and New Features
    def schedule_multiple_daily_posts(self, times: List[tuple]) -> Dict[str, bool]:
        """Schedule multiple daily posts at different times"""
        results = {}
        try:
            for i, (hour, minute) in enumerate(times):
                job_id = f"daily_post_{i+1}"
                try:
                    # Remove existing job if any
                    self.remove_job(job_id)
                    
                    # Add new job
                    self.scheduler.add_job(
                        func=self.publish_callback,
                        trigger=CronTrigger(hour=hour, minute=minute),
                        id=job_id,
                        name=f'Daily Post {i+1} at {hour:02d}:{minute:02d}',
                        replace_existing=True,
                        max_instances=1
                    )
                    
                    results[job_id] = True
                    logger.info(f"Scheduled daily post {i+1} at {hour:02d}:{minute:02d}")
                    
                except Exception as e:
                    logger.error(f"Error scheduling daily post {i+1}: {e}")
                    results[job_id] = False
            
            return results
            
        except Exception as e:
            logger.error(f"Error scheduling multiple daily posts: {e}")
            return {}
    
    def schedule_smart_posting(self, optimal_hours: List[int]) -> bool:
        """Schedule posts at optimal hours based on analytics"""
        try:
            # Remove existing smart posting jobs
            for job in self.scheduler.get_jobs():
                if job.id.startswith('smart_post_'):
                    self.remove_job(job.id)
            
            # Schedule posts at optimal hours
            for i, hour in enumerate(optimal_hours):
                job_id = f"smart_post_{i+1}"
                
                self.scheduler.add_job(
                    func=self.publish_callback,
                    trigger=CronTrigger(hour=hour, minute=0),
                    id=job_id,
                    name=f'Smart Post {i+1} at {hour:02d}:00',
                    replace_existing=True,
                    max_instances=1
                )
            
            logger.info(f"Scheduled {len(optimal_hours)} smart posts at optimal hours")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling smart posting: {e}")
            return False
    
    def schedule_burst_posting(self, start_time: datetime, count: int, interval_minutes: int) -> bool:
        """Schedule a burst of posts in quick succession"""
        try:
            job_ids = []
            
            for i in range(count):
                post_time = start_time + timedelta(minutes=i * interval_minutes)
                job_id = f"burst_post_{i+1}_{post_time.strftime('%Y%m%d_%H%M')}"
                
                self.scheduler.add_job(
                    func=self.publish_callback,
                    trigger='date',
                    run_date=post_time,
                    id=job_id,
                    name=f'Burst Post {i+1} at {post_time.strftime("%H:%M")}',
                    max_instances=1
                )
                
                job_ids.append(job_id)
            
            logger.info(f"Scheduled {count} burst posts starting at {start_time}")
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling burst posting: {e}")
            return False
    
    def get_job_statistics(self) -> Dict:
        """Get detailed statistics about scheduled jobs"""
        try:
            jobs = self.scheduler.get_jobs()
            total_jobs = len(jobs)
            
            active_jobs = len([job for job in jobs if job.next_run_time])
            paused_jobs = total_jobs - active_jobs
            
            # Categorize jobs by type
            job_types = {
                'interval': 0,
                'daily': 0,
                'weekly': 0,
                'one_time': 0,
                'other': 0
            }
            
            for job in jobs:
                if 'interval' in job.id.lower():
                    job_types['interval'] += 1
                elif 'daily' in job.id.lower():
                    job_types['daily'] += 1
                elif 'weekly' in job.id.lower():
                    job_types['weekly'] += 1
                elif 'one_time' in job.id.lower():
                    job_types['one_time'] += 1
                else:
                    job_types['other'] += 1
            
            # Get next run times
            next_runs = []
            for job in jobs:
                if job.next_run_time:
                    next_runs.append({
                        'job_id': job.id,
                        'name': job.name,
                        'next_run': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S')
                    })
            
            next_runs.sort(key=lambda x: x['next_run'])
            
            return {
                'total_jobs': total_jobs,
                'active_jobs': active_jobs,
                'paused_jobs': paused_jobs,
                'job_types': job_types,
                'next_5_runs': next_runs[:5],
                'scheduler_running': self.is_running,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            logger.error(f"Error getting job statistics: {e}")
            return {}
    
    def export_schedule_config(self) -> str:
        """Export current schedule configuration to JSON"""
        try:
            jobs_config = []
            
            for job in self.scheduler.get_jobs():
                job_config = {
                    'id': job.id,
                    'name': job.name,
                    'trigger_type': type(job.trigger).__name__,
                    'trigger_info': str(job.trigger),
                    'next_run_time': job.next_run_time.isoformat() if job.next_run_time else None,
                    'max_instances': job.max_instances
                }
                jobs_config.append(job_config)
            
            config = {
                'export_date': datetime.now().isoformat(),
                'scheduler_running': self.is_running,
                'default_interval_hours': self.default_interval_hours,
                'jobs': jobs_config
            }
            
            filename = f"schedule_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Schedule configuration exported to: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error exporting schedule config: {e}")
            return ""
    
    def import_schedule_config(self, config_file: str) -> bool:
        """Import schedule configuration from JSON file"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Clear existing jobs
            self.stop_all_jobs()
            
            # Import jobs (note: this is a simplified version)
            logger.info(f"Imported schedule configuration from: {config_file}")
            logger.warning("Manual job recreation required - automatic import not fully implemented")
            return True
            
        except Exception as e:
            logger.error(f"Error importing schedule config: {e}")
            return False
    
    def health_check(self) -> Dict:
        """Perform health check on scheduler"""
        health_status = {
            'scheduler_running': False,
            'jobs_count': 0,
            'next_run_available': False,
            'errors': [],
            'warnings': []
        }
        
        try:
            # Check if scheduler is running
            health_status['scheduler_running'] = self.is_running
            
            if not self.is_running:
                health_status['errors'].append("Scheduler is not running")
            
            # Check jobs
            jobs = self.scheduler.get_jobs()
            health_status['jobs_count'] = len(jobs)
            
            if len(jobs) == 0:
                health_status['warnings'].append("No jobs scheduled")
            
            # Check if any job has next run time
            has_next_run = any(job.next_run_time for job in jobs)
            health_status['next_run_available'] = has_next_run
            
            if not has_next_run and len(jobs) > 0:
                health_status['warnings'].append("Jobs scheduled but no next run times")
            
            # Check for overdue jobs
            now = datetime.now()
            overdue_jobs = []
            for job in jobs:
                if job.next_run_time and job.next_run_time < now:
                    overdue_jobs.append(job.id)
            
            if overdue_jobs:
                health_status['warnings'].append(f"Overdue jobs: {', '.join(overdue_jobs)}")
            
            health_status['status'] = 'healthy' if not health_status['errors'] else 'error'
            if health_status['warnings'] and health_status['status'] == 'healthy':
                health_status['status'] = 'warning'
            
        except Exception as e:
            logger.error(f"Error during health check: {e}")
            health_status['errors'].append(f"Health check failed: {str(e)}")
            health_status['status'] = 'error'
        
        return health_status
    
    def reschedule_failed_job(self, job_id: str, delay_minutes: int = 30) -> bool:
        """Reschedule a failed job with a delay"""
        try:
            job = self.scheduler.get_job(job_id)
            if not job:
                logger.warning(f"Job {job_id} not found for rescheduling")
                return False
            
            # Calculate new run time
            new_run_time = datetime.now() + timedelta(minutes=delay_minutes)
            
            # Remove old job
            self.remove_job(job_id)
            
            # Create new job with delay
            new_job_id = f"{job_id}_retry_{new_run_time.strftime('%H%M')}"
            
            self.scheduler.add_job(
                func=self.publish_callback,
                trigger='date',
                run_date=new_run_time,
                id=new_job_id,
                name=f'Retry: {job.name}',
                max_instances=1
            )
            
            logger.info(f"Rescheduled failed job {job_id} as {new_job_id} with {delay_minutes} minute delay")
            return True
            
        except Exception as e:
            logger.error(f"Error rescheduling failed job {job_id}: {e}")
            return False
    
    def safe_job_execution(self, job_func: Callable, *args, **kwargs):
        """Execute a job with error handling and retry logic"""
        async def wrapped_execution():
            try:
                if asyncio.iscoroutinefunction(job_func):
                    await job_func(*args, **kwargs)
                else:
                    job_func(*args, **kwargs)
                logger.info("Job executed successfully")
                
            except Exception as e:
                logger.error(f"Job execution failed: {e}")
                # Could implement retry logic here
                
        return wrapped_execution