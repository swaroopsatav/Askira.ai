import { Helmet } from 'react-helmet';
import Header from '../components/Header';

function About() {
  return (
    <>
      <div className="bg-gray-50 min-h-screen">
        <Helmet>
          <title>About AskIra - Our Mission and Team</title>
          <meta name="description" content="Learn about AskIra's mission, our team, and how we're using AI to revolutionize knowledge sharing and question answering." />
          <meta name="keywords" content="about AskIra, AI company, question answering platform, team, mission" />
          <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        </Helmet>

        {/* Hero Section */}
        <div className="bg-blue-700 text-white py-16">
          <div className="container mx-auto px-6 text-center">
            <h1 className="text-4xl md:text-5xl font-bold mb-4">About AskIra</h1>
            <p className="text-xl md:text-2xl max-w-3xl mx-auto">
              We're on a mission to make knowledge accessible to everyone through the power of artificial intelligence.
            </p>
          </div>
        </div>

        {/* Our Story */}
        <div className="container mx-auto px-6 py-16">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold mb-6">Our Story</h2>
            <p className="text-lg text-gray-700 mb-6">
              AskIra was founded in 2023 by a team of AI researchers and educators who recognized the potential of artificial intelligence to transform how people access information and learn.
            </p>
            <p className="text-lg text-gray-700 mb-6">
              We started with a simple idea: create an AI assistant that could provide accurate, helpful answers to any question. What began as a research project quickly evolved into a comprehensive platform that combines cutting-edge AI technology with human expertise.
            </p>
            <p className="text-lg text-gray-700 mb-6">
              Today, AskIra serves thousands of users worldwide, from students seeking homework help to professionals researching complex topics. Our AI continues to learn and improve with every interaction, making it smarter and more helpful every day.
            </p>
          </div>
        </div>

        {/* Our Mission */}
        <div className="bg-gray-100 py-16">
          <div className="container mx-auto px-6">
            <div className="max-w-4xl mx-auto">
              <h2 className="text-3xl font-bold mb-6">Our Mission</h2>
              <p className="text-lg text-gray-700 mb-6">
                At AskIra, our mission is to democratize access to knowledge and make learning more accessible, engaging, and personalized through artificial intelligence.
              </p>
              <div className="grid md:grid-cols-2 gap-8 mt-10">
                <div className="bg-white p-6 rounded-lg shadow-md">
                  <h3 className="text-xl font-semibold mb-3">Accessible Knowledge</h3>
                  <p className="text-gray-700">
                    We believe that everyone deserves access to accurate information, regardless of their background or resources. Our AI makes knowledge accessible to all.
                  </p>
                </div>
                <div className="bg-white p-6 rounded-lg shadow-md">
                  <h3 className="text-xl font-semibold mb-3">Personalized Learning</h3>
                  <p className="text-gray-700">
                    We're creating AI that adapts to each user's needs, providing personalized responses that match their level of understanding and learning style.
                  </p>
                </div>
                <div className="bg-white p-6 rounded-lg shadow-md">
                  <h3 className="text-xl font-semibold mb-3">Community Collaboration</h3>
                  <p className="text-gray-700">
                    We foster a community where experts and learners can collaborate, share insights, and help improve our AI's knowledge base.
                  </p>
                </div>
                <div className="bg-white p-6 rounded-lg shadow-md">
                  <h3 className="text-xl font-semibold mb-3">Ethical AI</h3>
                  <p className="text-gray-700">
                    We're committed to developing AI responsibly, with transparency, fairness, and user privacy as our guiding principles.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Our Team */}
        <div className="container mx-auto px-6 py-16">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold mb-6">Our Team</h2>
            <p className="text-lg text-gray-700 mb-10">
              AskIra is built by a diverse team of AI researchers, engineers, educators, and designers who are passionate about using technology to make learning more accessible.
            </p>
            <div className="grid md:grid-cols-3 gap-8">
              <div className="text-center">
                <div className="w-32 h-32 bg-gray-300 rounded-full mx-auto mb-4"></div>
                <h3 className="text-xl font-semibold">Dr. Sarah Chen</h3>
                <p className="text-gray-600">Co-Founder & CEO</p>
              </div>
              <div className="text-center">
                <div className="w-32 h-32 bg-gray-300 rounded-full mx-auto mb-4"></div>
                <h3 className="text-xl font-semibold">Michael Rodriguez</h3>
                <p className="text-gray-600">Co-Founder & CTO</p>
              </div>
              <div className="text-center">
                <div className="w-32 h-32 bg-gray-300 rounded-full mx-auto mb-4"></div>
                <h3 className="text-xl font-semibold">Dr. James Wilson</h3>
                <p className="text-gray-600">Chief AI Scientist</p>
              </div>
            </div>
          </div>
        </div>

        {/* Values */}
        <div className="bg-gray-100 py-16">
          <div className="container mx-auto px-6">
            <div className="max-w-4xl mx-auto">
              <h2 className="text-3xl font-bold mb-6">Our Values</h2>
              <div className="space-y-6">
                <div className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white font-bold">1</div>
                  </div>
                  <div className="ml-4">
                    <h3 className="text-xl font-semibold">Accuracy</h3>
                    <p className="text-gray-700 mt-2">We're committed to providing information that is accurate, reliable, and up-to-date.</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white font-bold">2</div>
                  </div>
                  <div className="ml-4">
                    <h3 className="text-xl font-semibold">Inclusivity</h3>
                    <p className="text-gray-700 mt-2">We design our platform to be accessible and useful for people of all backgrounds and abilities.</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white font-bold">3</div>
                  </div>
                  <div className="ml-4">
                    <h3 className="text-xl font-semibold">Privacy</h3>
                    <p className="text-gray-700 mt-2">We respect user privacy and are transparent about how we collect and use data.</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white font-bold">4</div>
                  </div>
                  <div className="ml-4">
                    <h3 className="text-xl font-semibold">Innovation</h3>
                    <p className="text-gray-700 mt-2">We continuously push the boundaries of what's possible with AI to create better learning experiences.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

export default About;
