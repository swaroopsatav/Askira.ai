import React from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Navigate } from 'react-router-dom';
import './StudentSection.css';

function StudentSection() {
  const { currentUser } = useAuth();

  // Redirect if user is not logged in or not a student
  if (!currentUser) {
    return <Navigate to="/login" />;
  }

  if (currentUser.role !== 'student') {
    return <Navigate to="/" />;
  }

  return (
    <main className="student-section">
      <div className="container py-5">
        <div className="row">
          <div className="col-12">
            <div className="section-header text-center mb-5">
              <h1 className="text-2xl font-bold mb-6">Student Dashboard</h1>
              <p className="lead">Subtitle</p>
            </div>
          </div>
        </div>

        <div className="row g-4">
          {/* Study Resources Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-book"></i>
                </div>
                <h3 className="card-title">{t('student.resources.title')}</h3>
                <p className="card-text">{t('student.resources.description')}</p>
                <button className="btn btn-primary">{t('student.resources.button')}</button>
              </div>
            </div>
          </div>

          {/* Study Groups Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-users"></i>
                </div>
                <h3 className="card-title">{t('student.groups.title')}</h3>
                <p className="card-text">{t('student.groups.description')}</p>
                <button className="btn btn-primary">{t('student.groups.button')}</button>
              </div>
            </div>
          </div>

          {/* Academic Calendar Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-calendar-alt"></i>
                </div>
                <h3 className="card-title">{t('student.calendar.title')}</h3>
                <p className="card-text">{t('student.calendar.description')}</p>
                <button className="btn btn-primary">{t('student.calendar.button')}</button>
              </div>
            </div>
          </div>

          {/* Assignments Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-tasks"></i>
                </div>
                <h3 className="card-title">{t('student.assignments.title')}</h3>
                <p className="card-text">{t('student.assignments.description')}</p>
                <button className="btn btn-primary">{t('student.assignments.button')}</button>
              </div>
            </div>
          </div>

          {/* Study Analytics Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-chart-line"></i>
                </div>
                <h3 className="card-title">{t('student.analytics.title')}</h3>
                <p className="card-text">{t('student.analytics.description')}</p>
                <button className="btn btn-primary">{t('student.analytics.button')}</button>
              </div>
            </div>
          </div>

          {/* Academic Support Card */}
          <div className="col-md-6 col-lg-4">
            <div className="card student-card h-100">
              <div className="card-body">
                <div className="card-icon">
                  <i className="fas fa-hands-helping"></i>
                </div>
                <h3 className="card-title">{t('student.support.title')}</h3>
                <p className="card-text">{t('student.support.description')}</p>
                <button className="btn btn-primary">{t('student.support.button')}</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}

export default StudentSection;