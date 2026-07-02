import numpy as np

def find_nearest_track(tracks, bale_box):
    """
    Given a list of DeepSORT Track objects and a bale bounding box (x1,y1,x2,y2),
    returns the track_id of the nearest confirmed person.
    """
    if not tracks or bale_box is None:
        return None

    bx_center = np.array([(bale_box[0]+bale_box[2])/2, (bale_box[1]+bale_box[3])/2])
    min_dist = float('inf')
    nearest_id = None

    for track in tracks:
        if not track.is_confirmed():
            continue
        ltrb = track.to_ltrb()  # (left, top, right, bottom)
        hx_center = np.array([(ltrb[0]+ltrb[2])/2, (ltrb[1]+ltrb[3])/2])
        dist = np.linalg.norm(bx_center - hx_center)
        if dist < min_dist:
            min_dist = dist
            nearest_id = track.track_id

    return nearest_id