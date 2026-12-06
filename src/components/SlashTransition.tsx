import React from 'react';

/**
 * Short samurai cut between the landing screen and the app (about one second):
 * a white slash is drawn from top right to bottom left, then the screen falls
 * apart along the cut and reveals the app. Presentation only, no state.
 */
export const SlashTransition: React.FC = () => (
  <div className="slash-fx" aria-hidden="true">
    <div className="slash-half slash-half-a">
      <img className="landing-bg" src="/samurai-bg.jpg" alt="" />
      <div className="landing-shade" />
    </div>
    <div className="slash-half slash-half-b">
      <img className="landing-bg" src="/samurai-bg.jpg" alt="" />
      <div className="landing-shade" />
    </div>
    <svg className="slash-line" viewBox="0 0 100 100" preserveAspectRatio="none">
      <line x1="68" y1="0" x2="32" y2="100" vectorEffect="non-scaling-stroke" />
    </svg>
  </div>
);

export default SlashTransition;
