import React, { useState } from 'react';
import TopicList from '../components/forum/TopicList';
import PostView from '../components/forum/PostView';
import StudyGroupList from '../components/forum/StudyGroupList';
import StudyGroupDetails from '../components/forum/StudyGroupDetails';

const forumPage = () => {
  const [selectedBoardId, setSelectedBoardId] = useState(null);
  const [selectedTopic, setSelectedTopic] = useState(null);
  const [selectedGroup, setSelectedGroup] = useState(null);

  return (
    <>
      {/* Static forum Landing Section */}
      <main id="pagemain">
        <section className="" id="askira-circle">
          <div className="container pb-4">
            <div className="row pt-5 mt-5 justify-content-center">
              <div className="col-12 col-md-10 col-lg-8">
                <div className="card shadow rounded-4 p-4 text-center bg-white">
                  <img src="/img/brand.png" alt="Askira's Circle" style={{ width: 80, marginBottom: 16 }} />
                  <h2 className="mb-3">Join the Askira's Circle</h2>
                  <p className="mb-4">
                    Welcome to Askira's Circle – our exclusive forum space for members to connect, share, and grow together.
                    Join the conversation, ask questions, and help shape the future of learning!
                  </p>
                  <div className="d-flex justify-content-center gap-3 mb-3 flex-wrap">
                    <a href="#" className="btn btn-gradient px-4">Join forum</a>
                    <a href="#" className="btn btn-outline-primary px-4">View Discussions</a>
                  </div>
                  <div className="text-start mt-4">
                    <h5 className="mb-2">Popular Discussions</h5>
                    <ul className="list-unstyled mb-0">
                      <li><a href="#" className="text-primary">How do you stay motivated to learn every day?</a></li>
                      <li><a href="#" className="text-primary">Share your favorite productivity hacks!</a></li>
                      <li><a href="#" className="text-primary">Weekly Challenge: Journaling for Growth</a></li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section id="subscriptionsections">
          <div className="container pb-5">
            <div className="row justify-content-center">
              <div className="col-12 col-md-12 col-lg-9">
                <h5 className="page-titles">forum</h5>
                <div className="d-flex justify-content-between align-items-start mb-5 gap-4 flex-column flex-md-row align-items-md-center">
                  <h1 className="font-45 mb-0">Building Bonds, Creating Futures</h1>
                </div>

                {/* Swiper Slider */}
                <div className="swiper mySwiper mb-5">
                  <div className="swiper-wrapper">
                    {[1, 2].map(i => (
                      <div className="swiper-slide" key={i}>
                        <div className="w-100 features-img position-relative sliders-image">
                          <img src="/img/feature1.jpg" alt="feature" />
                          <div className="w-100 d-flex justify-content-between align-items-center forum-contets gap-4 flex-column flex-md-row">
                            <div className="w-100 text-white">
                              <h3>The Learning League</h3>
                              <p className="mb-0">Lorem ipsum dolor sit amet, consectetur adipiscing elit.</p>
                            </div>
                            <a href="#" className="btn btn-light">View forum</a>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="swiper-pagination"></div>
                </div>

                {/* Our Communities */}
                <div className="row mb-5" id="forum-cards">
                  <div className="col-12 d-flex justify-content-between align-items-center mb-4">
                    <h4 className="mb-0">Our Communities</h4>
                    <a href="#" className="text-black">View All</a>
                  </div>
                  {[1, 2, 3].map(i => (
                    <div key={i} className="col-12 col-md-6 col-lg-4 d-flex align-items-stretch mb-4">
                      <div className="w-100 card">
                        <div className="card-img-top"><a href="#"><img src="/img/feature1.jpg" alt="feature" /></a></div>
                        <div className="card-body ps-0 pe-0">
                          <h4 className="card-title"><a href="#">Dream Team Scholars</a></h4>
                          <div className="card-text d-flex align-items-center gap-2 mb-3">
                            <img src="/img/members.png" alt="members" /> 1.2k members
                          </div>
                          <a href="#" className="btn btn-gradient">JOIN</a>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Study Groups */}
                <div className="row" id="study-group-cards">
                  <div className="col-12 d-flex justify-content-between align-items-center mb-4">
                    <h4 className="mb-0">Study Groups</h4>
                    <a href="#" className="text-black">View All</a>
                  </div>
                  {[1, 2, 3].map(i => (
                    <div key={i} className="col-12 col-md-6 col-lg-4 d-flex align-items-stretch mb-4">
                      <div className="w-100 card">
                        <div className="card-img-top"><a href="#"><img src="/img/feature1.jpg" alt="feature" /></a></div>
                        <div className="card-body ps-0 pe-0">
                          <h4 className="card-title"><a href="#">Dream Team Scholars</a></h4>
                          <div className="card-text d-flex align-items-center gap-2 mb-3">
                            <img src="/img/members.png" alt="members" /> 1.2k members
                          </div>
                          <a href="#" className="btn btn-gradient">JOIN</a>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Interactive forum React UI Section */}
      <div style={{ display: 'flex', flexDirection: 'row', minHeight: '100vh' }}>
        <div style={{ width: 300, borderRight: '1px solid #eee', padding: 16 }}>
          <h2>forum</h2>
          <div>
            <label htmlFor="board-select">Board:</label>
            <select
              id="board-select"
              value={selectedBoardId || ''}
              onChange={e => {
                setSelectedBoardId(e.target.value || null);
                setSelectedTopic(null);
                setSelectedGroup(null);
              }}
            >
              <option value="">-- Select Board --</option>
              <option value="1">General</option>
              <option value="2">Study</option>
            </select>
          </div>
          {selectedBoardId && (
            <>
              <div style={{ marginTop: 24 }}>
                <StudyGroupList
                  boardId={selectedBoardId}
                  onSelectGroup={group => {
                    setSelectedGroup(group);
                    setSelectedTopic(null);
                  }}
                />
              </div>
              <div style={{ marginTop: 24 }}>
                <TopicList
                  boardId={selectedBoardId}
                  onSelectTopic={topic => {
                    setSelectedTopic(topic);
                    setSelectedGroup(null);
                  }}
                />
              </div>
            </>
          )}
        </div>

        <div style={{ flex: 1, padding: 32 }}>
          {selectedGroup ? (
            <StudyGroupDetails group={selectedGroup} />
          ) : selectedTopic ? (
            <PostView topic={selectedTopic} />
          ) : (
            <div>
              <h2>Welcome to the forum!</h2>
              <p>Select a board, then a topic or study group to get started.</p>
            </div>
          )}
        </div>
      </div>
    </>
  );
};

export default forumPage;
